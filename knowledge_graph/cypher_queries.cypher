// Vérification initiale - Nombre de nœuds
MATCH (n)
RETURN count(n) AS total;

// Vérification initiale - Nombre de relations par type
MATCH ()-[r]->()
RETURN type(r) AS Relation,
       count(r) AS Nombre
ORDER BY Nombre DESC;

// Q1 - Les dix séances les plus volatiles
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
WHERE s.volatility20 IS NOT NULL
RETURN s.date AS Date,
       round(s.volatility20 * 100, 4) AS Volatilite_Pct
ORDER BY s.volatility20 DESC, Date ASC
LIMIT 10;

// Q2 - Séances dont le RSI est supérieur à 70
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
WHERE s.rsi14 > 70
RETURN s.date AS Date,
       round(s.close, 2) AS Cours_Cloture,
       round(s.rsi14, 2) AS RSI
ORDER BY s.rsi14 DESC, Date ASC;

// Contrôle Q2 - Nombre de séances
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
WHERE s.rsi14 > 70
RETURN count(s) AS Nombre_Seances;

// Q3 - Séances dont le rendement est inférieur à -3 %
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
WHERE s.`return` < -0.03
RETURN s.date AS Date,
       round(s.close, 2) AS Cours_Cloture,
       round(s.`return` * 100, 4) AS Rendement_Pct
ORDER BY s.`return` ASC, Date ASC;

// Contrôle Q3 - Nombre de séances
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
WHERE s.`return` < -0.03
RETURN count(s) AS Nombre_Seances;

// Q4 - Forte volatilité (90e percentile) et rendement négatif
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
WHERE s.volatility20 IS NOT NULL

WITH c, percentileCont(s.volatility20, 0.9) AS seuil

MATCH (c)-[:HAS_SESSION]->(s:TradingSession)
WHERE s.volatility20 >= seuil
  AND s.`return` < 0

RETURN c.ticker AS Entreprise,
       s.date AS Date,
       round(s.close, 2) AS Cours_Cloture,
       round(s.volatility20 * 100, 4) AS Volatilite_Pct,
       round(s.`return` * 100, 4) AS Rendement_Pct,
       round(seuil * 100, 4) AS Seuil_Pct

ORDER BY s.volatility20 DESC, Date ASC;


// Contrôle Q4 - Nombre de séances et seuil
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
WHERE s.volatility20 IS NOT NULL
WITH c, percentileCont(s.volatility20, 0.9) AS seuil
MATCH (c)-[:HAS_SESSION]->(s:TradingSession)
WHERE s.volatility20 >= seuil
  AND s.`return` < 0
RETURN count(s) AS Nombre_Seances,
       round(seuil * 100, 4) AS Seuil_Pct;

// Q5 - Prédictions associées aux séances et modèles générateurs
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
      -[:HAS_PREDICTION]->(p:Prediction)
      -[:GENERATED_BY]->(m:PredictionModel)

RETURN s.date AS Date_Reference,
       p.targetDate AS Date_Cible,
       m.name AS Modele,
       p.split AS Ensemble,
       round(p.predictedReturn * 100, 4) AS Prediction_Pct,
       round(p.actualReturn * 100, 4) AS Rendement_Reel_Pct

ORDER BY Date_Reference ASC, Modele ASC;

// Contrôle Q5 - Répartition des prédictions par modèle
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
      -[:HAS_PREDICTION]->(p:Prediction)
      -[:GENERATED_BY]->(m:PredictionModel)
RETURN m.name AS Modele,
       sum(CASE WHEN p.split = 'validation' THEN 1 ELSE 0 END) AS Validation,
       sum(CASE WHEN p.split = 'test' THEN 1 ELSE 0 END) AS Test,
       count(p) AS Total
ORDER BY Modele ASC;

// Q6 - Comparaison des modèles sur le test via NEXT_SESSION
MATCH (c:Company {ticker: 'AAPL'})
      -[:HAS_SESSION]->(s:TradingSession)
      -[:NEXT_SESSION]->(t:TradingSession)
MATCH (s)-[:HAS_PREDICTION]->(p:Prediction)
         -[:GENERATED_BY]->(m:PredictionModel)
WHERE p.split = 'test'
  AND p.predictionDate = s.date
  AND p.targetDate = t.date
  AND p.predictedReturn IS NOT NULL
  AND t.`return` IS NOT NULL
WITH m.name AS Modele, p.predictedReturn - t.`return` AS erreur
RETURN Modele,
       count(*) AS Nombre_Predictions,
       round(avg(abs(erreur)), 6) AS MAE,
       round(sqrt(avg(erreur * erreur)), 6) AS RMSE
ORDER BY RMSE ASC, Modele ASC;
