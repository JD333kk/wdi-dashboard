"""Couche d'accès aux données : requêtes DuckDB utilisées par l'application."""
import pathlib

import duckdb

from config import DB_PATH


def db_exists() -> bool:
    return pathlib.Path(DB_PATH).exists()


def connect():
    return duckdb.connect(DB_PATH, read_only=True)


def latest(con, country: str, indicator: str):
    """Dernière valeur disponible (value, year) ou None."""
    return con.execute(
        "SELECT value, year FROM wdi "
        "WHERE country = ? AND indicator = ? "
        "ORDER BY year DESC LIMIT 1",
        [country, indicator],
    ).fetchone()


def series(con, country: str, indicators):
    """Séries longues (year, indicator_label, value) pour un pays."""
    placeholders = ",".join(["?"] * len(indicators))
    return con.execute(
        f"SELECT year, indicator_label, value FROM wdi "
        f"WHERE country = ? AND indicator IN ({placeholders}) "
        f"ORDER BY year",
        [country, *indicators],
    ).df()


def compare_latest(con, indicator: str):
    """Dernière valeur de chaque pays pour un indicateur (comparaison régionale)."""
    return con.execute(
        "SELECT country_name, value, year FROM ("
        "  SELECT country_name, value, year, "
        "         row_number() OVER (PARTITION BY country ORDER BY year DESC) AS rn "
        "  FROM wdi WHERE indicator = ?"
        ") WHERE rn = 1 ORDER BY value DESC",
        [indicator],
    ).df()


def data_vintage(con) -> int:
    return con.execute("SELECT max(year) FROM wdi").fetchone()[0]
