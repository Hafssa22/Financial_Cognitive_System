
from neo4j_utils import get_neo4j_driver
import os

driver = get_neo4j_driver()

try:
    with driver.session(database=os.getenv("NEO4J_DATABASE")) as session:

        print("\n========== NOMBRE DE NOEUDS ==========")

        result = session.run("""
            MATCH (n)
            RETURN count(n) AS total
        """)

        print("Total :", result.single()["total"])

        print("\n========== NOEUDS PAR TYPE ==========")

        result = session.run("""
            MATCH (n)
            UNWIND labels(n) AS label
            RETURN label, count(*) AS total
            ORDER BY label
        """)

        for record in result:
            print(record["label"], ":", record["total"])

        print("\n========== RELATIONS PAR TYPE ==========")

        result = session.run("""
            MATCH ()-[r]->()
            RETURN type(r) AS relation, count(r) AS total
            ORDER BY relation
        """)

        for record in result:
            print(record["relation"], ":", record["total"])

finally:
    driver.close()
