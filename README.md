# Tender Dashboard - Calls for Tenders (Streamlit)

[🇫🇷 Version française](#tableau-de-bord---appels-doffres-streamlit)

Interactive web application for managing calls for tenders in public works.

## Installation

1. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the application

Run the Streamlit app:

```bash
streamlit run streamlit_app.py
```

The application will open automatically in your browser at: `http://localhost:8501`

## Features

- **Overview**: Dashboard with statistics and a summary of tenders
- **New tender**: Create tenders with lots, cost items, and risks
- **Tender list**: Detailed view of each tender
- **Visualizations**: Interactive charts (amount breakdown, timeline, risk matrix)
- **Decision support**: Evaluation module with weighted scores
- **Exports**: Export summaries and details to Excel

## File structure

- `solution.py`: Main source code with management classes
- `streamlit_app.py`: Streamlit web interface
- `requirements.txt`: Python dependencies
- `exports_ao/`: Folder for exported Excel files
- `graphiques_ao/`: Folder for generated charts

---

# Tableau de Bord - Appels d'Offres (Streamlit)

[🇬🇧 English version](#tender-dashboard---calls-for-tenders-streamlit)

Application web interactive pour la gestion des appels d'offres en travaux publics.

## Installation

1. Installer les dépendances :

```bash
pip install -r requirements.txt
```

## Lancement de l'application

Lancer l'application Streamlit :

```bash
streamlit run streamlit_app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse : `http://localhost:8501`

## Fonctionnalités

- **Vue d'ensemble** : Tableau de bord avec statistiques et synthèse des AO
- **Nouvel AO** : Création d'appels d'offres avec lots, postes de coûts et risques
- **Liste des AO** : Visualisation détaillée de chaque appel d'offres
- **Visualisations** : Graphiques interactifs (répartition des montants, timeline, matrice des risques)
- **Aide à la décision** : Module d'évaluation avec scores pondérés
- **Exports** : Export vers Excel des synthèses et détails

## Structure des fichiers

- `solution.py` : Code source principal avec les classes de gestion
- `streamlit_app.py` : Interface web Streamlit
- `requirements.txt` : Dépendances Python
- `exports_ao/` : Dossier pour les fichiers Excel exportés
- `graphiques_ao/` : Dossier pour les graphiques générés
