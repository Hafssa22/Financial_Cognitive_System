// Exécuter chaque requête séparément dans Query / Browser.
MATCH (n) RETURN labels(n) AS labels, count(*) AS total;
MATCH ()-[r]->() RETURN type(r) AS relation, count(*) AS total;
MATCH (c:Company)-[r:BELONGS_TO|LISTED_ON]->(x) RETURN c,r,x;
MATCH (c:Company {ticker:'AAPL'})-[h:HAS_SESSION]->(s:TradingSession {date:date('2026-01-09')})-[n:NEXT_SESSION]->(t:TradingSession), (s)-[p:HAS_PREDICTION]->(v:Prediction)-[g:GENERATED_BY]->(m:PredictionModel) RETURN c,h,s,n,t,p,v,g,m;
MATCH (s:TradingSession)-[:HAS_PREDICTION]->(p:Prediction)-[:GENERATED_BY]->(m:PredictionModel) RETURN s.date,p.targetDate,p.predictedReturn,m.name,p.split ORDER BY s.date LIMIT 12;
MATCH (p:Prediction) WHERE NOT EXISTS { MATCH (:TradingSession)-[:HAS_PREDICTION]->(p) } OR NOT EXISTS { MATCH (p)-[:GENERATED_BY]->(:PredictionModel) } RETURN count(p) AS orphan_predictions;
