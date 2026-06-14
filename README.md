# Tableau de bord de conjoncture économique — UEMOA

Application interactive qui transforme les indicateurs économiques de la
**Banque mondiale (WDI)** en lecture claire pour un décideur : croissance,
inflation, comptes extérieurs, comparaison régionale et suivi des critères de
convergence de l'UEMOA. Pensée pour la Côte d'Ivoire et ses voisins.

> Projet de portfolio « data science » — chaîne complète *ingestion → entrepôt
> → application*, conçue pour être reproductible et déployable.

## Architecture

```
API Banque mondiale (WDI)
        │  wbgapi
        ▼
   ingestion/wdi.py ──(Polars)──► data/wdi.parquet ──► DuckDB (data/economie.duckdb)
                                                              │
                                                       data_layer.py
                                                              │
                                                          app.py (Streamlit + Plotly)
```

| Maillon | Outil | Rôle |
|---|---|---|
| Extraction | `wbgapi` | interroge l'API WDI |
| Mise en forme | `Polars` | format long, libellés, unités |
| Entrepôt | `DuckDB` | base analytique locale, sans serveur |
| Application | `Streamlit` + `Plotly` | cartes KPI, courbes, comparaison, convergence |

## Démarrage rapide

```bash
pip install -r requirements.txt      # 1. dépendances
python -m ingestion.wdi              # 2. télécharge les données WDI
streamlit run app.py                 # 3. lance l'application
```

Au premier lancement sans base, l'application propose aussi de la construire
directement depuis un bouton (utile pour un déploiement).

## Indicateurs suivis

Croissance du PIB réel, inflation (IPC), PIB par habitant, solde courant, IDE
entrants, exportations, solde budgétaire et dette publique — pour les huit pays
de l'UEMOA, de 2000 à aujourd'hui.

Les critères de convergence affichés (inflation ≤ 3 %, déficit ≤ 3 % du PIB,
dette ≤ 70 % du PIB) s'appuient sur les séries WDI. Les séries budgétaires y
sont parfois lacunaires pour la Côte d'Ivoire : elles seront **complétées via la
BCEAO** dans une prochaine itération (voir feuille de route).

## Structure

```
wdi-dashboard/
├── app.py              # application Streamlit
├── data_layer.py       # requêtes DuckDB
├── config.py           # indicateurs, pays, critères, chemins
├── ingestion/
│   └── wdi.py          # ingestion API Banque mondiale
├── data/               # base et Parquet (ignorés par git)
├── requirements.txt
└── environment.yml
```

## Déploiement

Le dépôt se déploie tel quel sur **Streamlit Community Cloud** (gratuit) : il
suffit de pointer vers `app.py`. La base se reconstruit au premier lancement via
le bouton d'ingestion.

## Feuille de route

- [ ] Intégrer les séries BCEAO (IHPC, monnaie, TOFE) via exports edenpub
- [ ] Compléter les critères de convergence budgétaires
- [ ] Ajouter le FMI (IFS) pour combler les valeurs manquantes
- [ ] Mettre en cache les requêtes et planifier un rafraîchissement mensuel

## Sources

- Banque mondiale — *World Development Indicators* (API ouverte)
- BCEAO — base de données économiques et financières (edenpub) *[à venir]*

## Licence

MIT.
