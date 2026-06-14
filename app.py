"""Tableau de bord de conjoncture économique — UEMOA (données Banque mondiale)."""
import pandas as pd
import plotly.express as px
import streamlit as st

import config as cfg
import data_layer as dl

st.set_page_config(page_title="Conjoncture économique — UEMOA", layout="wide")

st.title("Conjoncture économique · UEMOA")
st.caption("Source : Banque mondiale — World Development Indicators (WDI)")


@st.cache_resource
def get_con():
    return dl.connect()


def fmt(value: float, unit: str) -> str:
    if unit == "USD":
        return f"{value:,.0f} {unit}".replace(",", " ")
    return f"{value:,.1f} {unit}"


# --- Construction de la base si absente -------------------------------------
if not dl.db_exists():
    st.warning("La base de données n'existe pas encore.")
    st.write("Construisez-la en ligne de commande :")
    st.code("python -m ingestion.wdi", language="bash")
    if st.button("…ou la construire maintenant depuis l'API Banque mondiale"):
        with st.spinner("Téléchargement des séries WDI…"):
            from ingestion.wdi import build
            build()
        st.cache_resource.clear()
        st.rerun()
    st.stop()

con = get_con()

# --- Sélecteur de pays -------------------------------------------------------
name_to_code = {name: code for code, name in cfg.COUNTRIES.items()}
default_name = cfg.COUNTRIES[cfg.PRIMARY]
sel = st.columns([1, 3])[0]
with sel:
    name = st.selectbox(
        "Pays", list(name_to_code),
        index=list(name_to_code).index(default_name),
    )
country = name_to_code[name]

# --- Cartes KPI --------------------------------------------------------------
cols = st.columns(len(cfg.KPI_CARDS))
for col, ind in zip(cols, cfg.KPI_CARDS):
    label, unit = cfg.INDICATORS[ind]
    row = dl.latest(con, country, ind)
    with col:
        if row is None:
            st.metric(label, "n/d")
        else:
            value, year = row
            st.metric(f"{label} ({year})", fmt(value, unit))

# --- Courbe croissance / inflation ------------------------------------------
df = dl.series(con, country, cfg.CHART_INDICATORS)
if not df.empty:
    fig = px.line(
        df, x="year", y="value", color="indicator_label",
        labels={"year": "Année", "value": "%", "indicator_label": ""},
        title=f"Croissance du PIB et inflation — {name}",
        markers=True,
    )
    fig.update_layout(legend_title_text="", margin=dict(t=50, l=0, r=0, b=0))
    st.plotly_chart(fig, use_container_width=True)

# --- Comparaison régionale ---------------------------------------------------
st.subheader("Comparaison régionale")
cmp = dl.compare_latest(con, cfg.COMPARE_INDICATOR)
if not cmp.empty:
    lab, lab_unit = cfg.INDICATORS[cfg.COMPARE_INDICATOR]
    cmp = cmp.assign(focus=cmp["country_name"].eq(name).map({True: name, False: "UEMOA"}))
    fig2 = px.bar(
        cmp, x="country_name", y="value", color="focus",
        labels={"country_name": "", "value": lab_unit, "focus": ""},
        title=f"{lab} — dernière année disponible",
    )
    fig2.update_layout(showlegend=False, margin=dict(t=50, l=0, r=0, b=0))
    st.plotly_chart(fig2, use_container_width=True)

# --- Critères de convergence UEMOA ------------------------------------------
st.subheader("Critères de convergence UEMOA")
rows = []
for crit in cfg.CONVERGENCE:
    row = dl.latest(con, country, crit["indicator"])
    norme = f'{crit["op"]} {crit["norm"]:g} {crit["unit"]}'
    if row is None:
        rows.append([crit["label"], "n/d", norme, "donnée WDI manquante"])
    else:
        value, year = row
        ok = value <= crit["norm"] if crit["op"] == "<=" else value >= crit["norm"]
        rows.append([
            crit["label"],
            f'{value:,.1f} {crit["unit"]} ({year})',
            norme,
            "respecté" if ok else "dépassé",
        ])
st.dataframe(
    pd.DataFrame(rows, columns=["Critère", "Valeur", "Norme", "Statut"]),
    hide_index=True, use_container_width=True,
)

st.caption(
    f"Données WDI — dernière année couverte : {dl.data_vintage(con)}. "
    "Les séries budgétaires manquantes seront complétées via la BCEAO."
)
