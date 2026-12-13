# Financial Cognitive System

## Présentation

Financial Cognitive System est un système cognitif d'analyse des marchés financiers et de prévision des rendements boursiers.
Le projet combine l'analyse financière, le Machine Learning et l'ingénierie des connaissances pour étudier les données boursières d'Apple Inc. (AAPL) à travers une application interactive.

## Fonctionnalités

- Acquisition, nettoyage et analyse exploratoire des données financières.
- Calcul des indicateurs techniques et statistiques.
- Prévision des rendements par régression linéaire et Random Forest.
- Modélisation des connaissances financières avec Protégé et OWL.
- Construction et interrogation d'un graphe de connaissances Neo4j.
- Visualisation interactive des données et des résultats avec Streamlit.

## Technologies utilisées

| Domaine | Technologies |
|---|---|
| Acquisition et traitement | Python, yfinance, Pandas, NumPy |
| Visualisation | Matplotlib, Seaborn |
| Machine Learning | Scikit-learn |
| Ingénierie des connaissances | Protégé, OWL, HermiT |
| Base de données graphe | Neo4j, Cypher |
| Interface utilisateur | Streamlit |

## Principaux résultats

| Indicateur | Résultat |
|---|---:|
| Séances boursières | 1 500 |
| Indicateurs financiers | 6 |
| Modèles prédictifs | 2 + baseline |
| Prédictions générées | 1 329 |
| Classes ontologiques | 6 |
| Propriétés d'objet | 6 |
| Propriétés de données | 21 |
| Individus ontologiques | 14 |
| Nœuds Neo4j | 2 835 |
| Relations Neo4j | 5 659 |
| Contraintes d'unicité | 6 |

L'importation du graphe est reproductible et ne génère pas de nouveaux doublons. Les résultats prédictifs montrent néanmoins les limites des modèles face à la volatilité des marchés financiers.

## Installation et lancement

### 1. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 2. Configurer Neo4j

Configurer les variables d'environnement à partir du fichier `.env.example` :

```env
NEO4J_URI=
NEO4J_USER=
NEO4J_PASSWORD=
NEO4J_DATABASE=
```

Les identifiants de connexion doivent rester confidentiels.

### 3. Importer le graphe de connaissances

```bash
python knowledge_graph/import_graph.py --check-only
python knowledge_graph/import_graph.py
```

### 4. Lancer l'application

```bash
streamlit run dashboard/app.py
```

## Application Streamlit

L'application propose quatre espaces d'exploration :

- Tableau de bord financier.
- Analyse des indicateurs techniques.
- Comparaison des résultats prédictifs.
- Exploration du graphe de connaissances.

## Équipe du projet

- Hafssa
- Imane
- Nada
