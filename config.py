"""Configuration centrale du tableau de bord (indicateurs, pays, chemins)."""

# Indicateurs WDI : code -> (libellé, unité)
INDICATORS = {
    "NY.GDP.MKTP.KD.ZG":    ("Croissance du PIB réel", "%"),
    "FP.CPI.TOTL.ZG":       ("Inflation (IPC)", "%"),
    "NY.GDP.PCAP.CD":       ("PIB par habitant", "USD"),
    "BN.CAB.XOKA.GD.ZS":    ("Solde courant", "% du PIB"),
    "BX.KLT.DINV.WD.GD.ZS": ("IDE entrants", "% du PIB"),
    "NE.EXP.GNFS.ZS":       ("Exportations", "% du PIB"),
    "GC.NLD.TOTL.GD.ZS":    ("Solde budgétaire", "% du PIB"),
    "GC.DOD.TOTL.GD.ZS":    ("Dette publique", "% du PIB"),
}

# Pays de l'UEMOA : code ISO3 -> nom
COUNTRIES = {
    "CIV": "Côte d'Ivoire",
    "BEN": "Bénin",
    "BFA": "Burkina Faso",
    "GNB": "Guinée-Bissau",
    "MLI": "Mali",
    "NER": "Niger",
    "SEN": "Sénégal",
    "TGO": "Togo",
}
PRIMARY = "CIV"

START_YEAR = 2000
END_YEAR = 2025

DB_PATH = "data/economie.duckdb"
PARQUET_PATH = "data/wdi.parquet"

# Indicateurs mis en avant en cartes KPI
KPI_CARDS = [
    "NY.GDP.MKTP.KD.ZG",
    "FP.CPI.TOTL.ZG",
    "BN.CAB.XOKA.GD.ZS",
    "NY.GDP.PCAP.CD",
]

# Courbe principale et comparaison régionale
CHART_INDICATORS = ("NY.GDP.MKTP.KD.ZG", "FP.CPI.TOTL.ZG")
COMPARE_INDICATOR = "NY.GDP.MKTP.KD.ZG"

# Critères de convergence UEMOA (les séries budgétaires WDI sont parfois
# lacunaires pour la CI : elles seront complétées via la BCEAO).
CONVERGENCE = [
    {"label": "Inflation (IPC)",   "indicator": "FP.CPI.TOTL.ZG",    "op": "<=", "norm": 3.0,  "unit": "%"},
    {"label": "Solde budgétaire",  "indicator": "GC.NLD.TOTL.GD.ZS", "op": ">=", "norm": -3.0, "unit": "% du PIB"},
    {"label": "Dette publique",    "indicator": "GC.DOD.TOTL.GD.ZS", "op": "<=", "norm": 70.0, "unit": "% du PIB"},
]
