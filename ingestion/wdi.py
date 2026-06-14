"""Ingestion des World Development Indicators (Banque mondiale).

Récupère les séries via l'API WDI (paquet wbgapi), les met en forme avec
Polars, puis écrit un fichier Parquet et une table DuckDB.

Usage : python -m ingestion.wdi
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

import duckdb
import polars as pl
import wbgapi as wb

from config import (
    INDICATORS, COUNTRIES, START_YEAR, END_YEAR, DB_PATH, PARQUET_PATH,
)


def fetch() -> pl.DataFrame:
    """Télécharge les séries WDI et renvoie un DataFrame Polars en format long."""
    raw = wb.data.DataFrame(
        list(INDICATORS),
        economy=list(COUNTRIES),
        time=range(START_YEAR, END_YEAR + 1),
        columns="series",
        numericTimeKeys=True,
        skipBlanks=True,
    ).reset_index()

    series_cols = [c for c in raw.columns if c not in ("economy", "time")]

    long = (
        pl.from_pandas(raw)
        .unpivot(
            index=["economy", "time"],
            on=series_cols,
            variable_name="indicator",
            value_name="value",
        )
        .drop_nulls("value")
        .rename({"economy": "country", "time": "year"})
    )

    labels = pl.DataFrame({
        "indicator": list(INDICATORS),
        "indicator_label": [v[0] for v in INDICATORS.values()],
        "unit": [v[1] for v in INDICATORS.values()],
    })
    names = pl.DataFrame({
        "country": list(COUNTRIES),
        "country_name": list(COUNTRIES.values()),
    })

    return (
        long.join(labels, on="indicator")
        .join(names, on="country")
        .select(
            "country", "country_name", "indicator",
            "indicator_label", "unit", "year", "value",
        )
        .with_columns(pl.col("year").cast(pl.Int32))
        .sort("country", "indicator", "year")
    )


def build() -> pl.DataFrame:
    """Écrit le Parquet et la table DuckDB. Renvoie le DataFrame chargé."""
    pathlib.Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    df = fetch()
    df.write_parquet(PARQUET_PATH)
    con = duckdb.connect(DB_PATH)
    con.execute(
        f"CREATE OR REPLACE TABLE wdi AS "
        f"SELECT * FROM read_parquet('{PARQUET_PATH}')"
    )
    con.close()
    return df


def coverage(df: pl.DataFrame) -> None:
    """Affiche un rapport de couverture pour vérifier les séries lacunaires."""
    print(
        f"{df.height} observations · "
        f"{df['country'].n_unique()} pays · "
        f"{df['indicator'].n_unique()} indicateurs"
    )
    cov = (
        df.group_by("indicator_label")
        .agg(
            pl.col("year").min().alias("an_min"),
            pl.col("year").max().alias("an_max"),
            pl.len().alias("n_obs"),
        )
        .sort("indicator_label")
    )
    with pl.Config(tbl_rows=-1):
        print(cov)


if __name__ == "__main__":
    print("Téléchargement des séries WDI (Banque mondiale)…")
    data = build()
    coverage(data)
    print(f"\nBase écrite : {DB_PATH}")
    print(f"Parquet     : {PARQUET_PATH}")
