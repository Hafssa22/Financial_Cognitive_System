# Financial Cognitive System

## 1. Présentation du projet

**Financial Cognitive System** est un système intelligent d'analyse et de prédiction financière basé sur les données boursières d'Apple (AAPL).

L'objectif est de combiner plusieurs approches de l'informatique cognitive afin de transformer des données financières en informations exploitables :

- Préparation et analyse exploratoire des données boursières.
- Calcul d'indicateurs financiers.
- Modélisation prédictive des rendements.
- Représentation des connaissances à travers une ontologie OWL.
- Construction et interrogation d'un graphe de connaissances avec Neo4j.
- Développement d'un tableau de bord interactif avec Streamlit.

## 2. Objectifs

Le projet vise à :

- Analyser l'évolution historique du cours de l'action Apple.
- Identifier les tendances et les comportements du marché.
- Exploiter des indicateurs techniques pour enrichir les données.
- Prédire les rendements financiers à l'aide de modèles de Machine Learning.
- Structurer les connaissances financières dans une ontologie.
- Relier les données, les prédictions et les modèles dans un graphe de connaissances.
- Faciliter l'exploration des résultats grâce à une interface interactive.

## 3. Technologies utilisées

| Domaine | Technologies |
|---|---|
| Programmation | Python |
| Manipulation des données | Pandas, NumPy |
| Visualisation | Matplotlib, Plotly |
| Machine Learning | Scikit-learn |
| Notebooks | Jupyter Notebook |
| Ontologie | Protégé, OWL |
| Graphe de connaissances | Neo4j, Cypher |
| Interface utilisateur | Streamlit |
| Configuration | Python dotenv |

## 4. Architecture du projet

```text
Financial_Cognitive_System/
│
├── data/
│   ├── stock_AAPL_1500.csv
│   ├── stock_AAPL_cleaned.csv
│   ├── stock_AAPL_prepared.csv
│   └── predictions.csv
│
├── notebooks/
│   ├── 01_Data_Preparation.ipynb
│   ├── 02_Exploratory_Analysis.ipynb
│   ├── 03_Predictive_Modeling.ipynb
│   └── 04_Knowledge_Graph_Neo4j.ipynb
│
├── models/
│   ├── linear_regression.pkl
│   └── random_forest.pkl
│
├── results/
│
├── ontology/
│
├── knowledge_graph/
│   ├── cypher_queries.cypher
│   ├── import_graph.py
│   ├── validation.cypher
│   └── screenshots/
│
├── dashboard/
│   ├── app.py
│   ├── neo4j_utils.py
│   ├── neo4j_queries.py
│   └── neo4j_inspect.py
│
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## 5. Méthodologie et phases de réalisation

### Phase 1 — Collecte et préparation des données

- Collecte de 1 500 séances boursières d'Apple.
- Nettoyage et vérification des données.
- Préparation du jeu de données pour les analyses et la modélisation.

### Phase 2 — Analyse exploratoire des données

- Étude de l'évolution historique des cours.
- Analyse des volumes de transactions.
- Visualisation des tendances et des comportements financiers.
- Calcul et analyse des indicateurs financiers.

### Phase 3 — Modélisation prédictive

- Entraînement de modèles de Machine Learning.
- Utilisation de Linear Regression et Random Forest.
- Comparaison avec une baseline.
- Évaluation des performances à l'aide de métriques telles que MAE et RMSE.
- Génération de 1 329 prédictions.

### Phase 4 — Conception de l'ontologie

- Modélisation des concepts du domaine financier.
- Définition des classes et des propriétés.
- Structuration des relations entre les concepts avec OWL.
- Création et vérification de l'ontologie avec Protégé.

**Résultats :**
- 6 classes.
- 21 propriétés de données.
- 14 individus.

### Phase 5 — Construction du graphe de connaissances

- Modélisation des données financières dans Neo4j.
- Création des nœuds et des relations.
- Importation des données et des prédictions.
- Exploration du graphe avec le langage Cypher.

### Phase 6 — Requêtes et validation du graphe

- Vérification de la structure du graphe.
- Analyse des relations entre les séances, les prédictions et les modèles.
- Exécution de requêtes Cypher pour extraire des informations financières.
- Validation des données intégrées dans Neo4j.

### Phase 7 — Développement du tableau de bord

Développement d'une application interactive avec Streamlit permettant d'explorer les résultats du système.

L'application propose quatre vues principales :

1. **Dashboard financier**
   - Sélection des périodes.
   - Indicateurs clés.
   - Évolution des prix et des volumes.

2. **Analyse des indicateurs**
   - Visualisation des indicateurs techniques.
   - Analyse du RSI et de la volatilité.
   - Exploration des moyennes mobiles.

3. **Résultats prédictifs**
   - Sélection du modèle.
   - Visualisation des valeurs réelles et prédites.
   - Consultation des métriques de performance.

4. **Graphe de connaissances**
   - Connexion à Neo4j.
   - Statistiques des nœuds et des relations.
   - Visualisation interactive d'un échantillon du graphe.
   - Exécution de six requêtes Cypher prédéfinies.

## 6. Principaux résultats

| Élément | Résultat |
|---|---:|
| Séances boursières | 1 500 |
| Indicateurs financiers | 6 |
| Modèles prédictifs | 2 |
| Baseline | 1 |
| Prédictions générées | 1 329 |
| Classes de l'ontologie | 6 |
| Propriétés de données | 21 |
| Individus de l'ontologie | 14 |
| Nœuds Neo4j | 2 835 |
| Relations Neo4j | 5 659 |
| Requêtes Cypher intégrées | 6 |

## 7. Installation et exécution

### Prérequis

- Python installé.
- Git.
- Neo4j AuraDB ou une instance Neo4j accessible.
- Un environnement virtuel Python.

### 1. Cloner le projet

```bash
git clone https://github.com/Hafssa22/Financial_Cognitive_System.git
cd Financial_Cognitive_System
```

### 2. Créer un environnement virtuel

```bash
python -m venv .venv
```

### 3. Activer l'environnement

Sous Windows PowerShell :

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 5. Configurer Neo4j

Créer un fichier `.env` à la racine du projet à partir de `.env.example`, puis renseigner les paramètres de connexion :

```env
NEO4J_URI=neo4j+s://your-instance-uri
NEO4J_USER=your-username
NEO4J_PASSWORD=your-password
NEO4J_DATABASE=neo4j
```

**Important :** ne jamais publier le fichier `.env` ni les identifiants de connexion sur GitHub.

### 6. Lancer l'application

Depuis la racine du projet :

```bash
streamlit run dashboard/app.py
```

L'application sera accessible dans le navigateur à l'adresse locale affichée par Streamlit.

## 8. Sécurité et configuration

- Les identifiants Neo4j sont stockés dans un fichier `.env`.
- Le fichier `.env` est exclu du dépôt Git grâce au `.gitignore`.
- La connexion à Neo4j utilise une connexion sécurisée TLS.
- Le fichier `.env.example` sert de modèle de configuration sans contenir de véritables identifiants.

## 9. Équipe du projet

- Hafssa
- Imane
- Nada

---

**Financial Cognitive System — Projet de Cognitive Computing**
