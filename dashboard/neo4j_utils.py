
import os
import ssl
import certifi
import pandas as pd

from pathlib import Path
from dotenv import load_dotenv
from neo4j import GraphDatabase

# Charger les variables d'environnement
PROJECT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_DIR / ".env")


def get_neo4j_driver():
    uri = os.getenv("NEO4J_URI")
    user = os.getenv("NEO4J_USER")
    password = os.getenv("NEO4J_PASSWORD")

    if not uri or not user or not password:
        raise ValueError(
            "Configuration Neo4j incomplète. Vérifiez le fichier .env."
        )

    # Utiliser le contexte TLS de Certifi
    ssl_context = ssl.create_default_context(
        cafile=certifi.where()
    )

    # Le contexte SSL personnalisé nécessite neo4j://
    if uri.startswith("neo4j+s://"):
        uri = uri.replace("neo4j+s://", "neo4j://", 1)

    return GraphDatabase.driver(
        uri,
        auth=(user, password),
        ssl_context=ssl_context
    )


def test_connection():
    driver = get_neo4j_driver()

    try:
        driver.verify_connectivity()

        with driver.session(
            database=os.getenv("NEO4J_DATABASE")
        ) as session:
            result = session.run("RETURN 1 AS test")
            return result.single()["test"]

    finally:
        driver.close()

def get_graph_statistics():
    """Récupérer les statistiques globales du graphe Neo4j."""

    driver = get_neo4j_driver()

    try:
        with driver.session(
            database=os.getenv("NEO4J_DATABASE")
        ) as session:

            result = session.run("""
                MATCH (n)
                WITH count(n) AS total_nodes
                MATCH ()-[r]->()
                RETURN total_nodes,
                       count(r) AS total_relationships
            """)

            record = result.single()

            return {
                "nodes": record["total_nodes"],
                "relationships": record["total_relationships"]
            }

    finally:
        driver.close()


def execute_cypher(query):
    """Exécuter une requête Cypher et retourner ses résultats."""

    driver = get_neo4j_driver()

    try:
        with driver.session(
            database=os.getenv("NEO4J_DATABASE")
        ) as session:

            result = session.run(query)

            records = [dict(record) for record in result]

            df = pd.DataFrame(records)

            # Convertir les dates Neo4j en chaînes
            for column in df.columns:
                df[column] = df[column].apply(
                    lambda value: str(value)
                    if value is not None
                    and not isinstance(value, (str, int, float, bool))
                    else value
                )

            return df

    finally:
        driver.close()


def get_node_statistics():
    """Récupérer le nombre de nœuds par type."""

    driver = get_neo4j_driver()

    try:
        with driver.session(
            database=os.getenv("NEO4J_DATABASE")
        ) as session:

            result = session.run("""
                MATCH (n)
                UNWIND labels(n) AS label
                RETURN label AS Type,
                       count(*) AS Nombre
                ORDER BY Type
            """)

            return pd.DataFrame(
                [dict(record) for record in result]
            )

    finally:
        driver.close()


def get_relationship_statistics():
    """Récupérer le nombre de relations par type."""

    driver = get_neo4j_driver()

    try:
        with driver.session(
            database=os.getenv("NEO4J_DATABASE")
        ) as session:

            result = session.run("""
                MATCH ()-[r]->()
                RETURN type(r) AS Relation,
                       count(r) AS Nombre
                ORDER BY Relation
            """)

            return pd.DataFrame(
                [dict(record) for record in result]
            )

    finally:
        driver.close()

def get_graph_edges():
    """Récupérer un échantillon des relations du graphe."""

    driver = get_neo4j_driver()

    query = """
    MATCH (c:Company {ticker: 'AAPL'})-[r]->(x)
    WHERE type(r) IN ['BELONGS_TO', 'LISTED_ON']
    RETURN elementId(c) AS source_id,
           coalesce(c.ticker, c.name) AS source,
           labels(c)[0] AS source_type,
           elementId(x) AS target_id,
           coalesce(x.name, x.ticker) AS target,
           labels(x)[0] AS target_type,
           type(r) AS relation

    UNION ALL

    MATCH (c:Company {ticker: 'AAPL'})-[:HAS_SESSION]->(s:TradingSession)
    WITH c, s
    ORDER BY s.date DESC
    LIMIT 6
    MATCH (c)-[r:HAS_SESSION]->(s)
    RETURN elementId(c) AS source_id,
           c.ticker AS source,
           'Company' AS source_type,
           elementId(s) AS target_id,
           toString(s.date) AS target,
           'TradingSession' AS target_type,
           type(r) AS relation

    UNION ALL

    MATCH (c:Company {ticker: 'AAPL'})-[:HAS_SESSION]->(s:TradingSession)
    WITH s
    ORDER BY s.date DESC
    LIMIT 6
    MATCH (s)-[r:HAS_PREDICTION]->(p:Prediction)
    RETURN elementId(s) AS source_id,
           toString(s.date) AS source,
           'TradingSession' AS source_type,
           elementId(p) AS target_id,
           elementId(p) AS target,
           'Prediction' AS target_type,
           type(r) AS relation

    UNION ALL

    MATCH (c:Company {ticker: 'AAPL'})-[:HAS_SESSION]->(s:TradingSession)
    WITH s
    ORDER BY s.date DESC
    LIMIT 6
    MATCH (s)-[:HAS_PREDICTION]->(p:Prediction)
          -[r:GENERATED_BY]->(m:PredictionModel)
    RETURN elementId(p) AS source_id,
           elementId(p) AS source,
           'Prediction' AS source_type,
           elementId(m) AS target_id,
           m.name AS target,
           'PredictionModel' AS target_type,
           type(r) AS relation
    """

    try:
        with driver.session(
            database=os.getenv("NEO4J_DATABASE")
        ) as session:

            result = session.run(query)

            return pd.DataFrame(
                [dict(record) for record in result]
            )

    finally:
        driver.close()

