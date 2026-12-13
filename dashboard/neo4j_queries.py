
# ==========================================
# REQUÊTES CYPHER - FINANCIAL COGNITIVE SYSTEM
# ==========================================

QUERIES = {

    "Q1 - Top 10 des sessions les plus volatiles": """
        MATCH (c:Company {ticker: 'AAPL'})
              -[:HAS_SESSION]->(s:TradingSession)
        WHERE s.volatility20 IS NOT NULL
        RETURN s.date AS Date,
               round(s.volatility20 * 100, 4) AS Volatilite_Pct
        ORDER BY s.volatility20 DESC, Date ASC
        LIMIT 10
    """,

    "Q2 - Sessions avec RSI supérieur à 70": """
        MATCH (c:Company {ticker: 'AAPL'})
              -[:HAS_SESSION]->(s:TradingSession)
        WHERE s.rsi14 > 70
        RETURN s.date AS Date,
               round(s.close, 2) AS Cours_Cloture,
               round(s.rsi14, 2) AS RSI
        ORDER BY s.rsi14 DESC, Date ASC
    """,

    "Q3 - Rendements inférieurs à -3%": """
        MATCH (c:Company {ticker: 'AAPL'})
              -[:HAS_SESSION]->(s:TradingSession)
        WHERE s.`return` < -0.03
        RETURN s.date AS Date,
               round(s.close, 2) AS Cours_Cloture,
               round(s.`return` * 100, 4) AS Rendement_Pct
        ORDER BY s.`return` ASC, Date ASC
    """,

    "Q4 - Forte volatilité et rendement négatif": """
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
        ORDER BY s.volatility20 DESC, Date ASC
    """,

    "Q5 - Exploration des prédictions par modèle": """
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
        ORDER BY Date_Reference ASC, Modele ASC
    """,

    "Q6 - Performance des modèles sur le test": """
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
        WITH m.name AS Modele,
             p.predictedReturn - t.`return` AS erreur
        RETURN Modele,
               count(*) AS Nombre_Predictions,
               round(avg(abs(erreur)), 6) AS MAE,
               round(sqrt(avg(erreur * erreur)), 6) AS RMSE
        ORDER BY RMSE ASC, Modele ASC
    """
}
