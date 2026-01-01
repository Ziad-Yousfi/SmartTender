# Tableau de Bord - Appels d'Offres (Streamlit)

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

