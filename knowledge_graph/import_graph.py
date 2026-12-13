"""Import reproductible, sans secrets enregistrés. Python 3.10+."""
import argparse, os, getpass
from pathlib import Path
import pandas as pd
import numpy as np
ROOT = Path(__file__).resolve().parent
MODELS = {'Baseline':'Zero_Return_Baseline','Linear Regression':'Linear_Regression','Random Forest':'Random_Forest_Regressor'}
MAP = {'Open':'open','High':'high','Low':'low','Close':'close','Volume':'volume','Return':'return','SMA_7':'sma7','SMA_20':'sma20','RSI_14':'rsi14','Volatility_20':'volatility20','High_Low_Range':'highLowRange'}
def prepare():
    d = pd.read_csv(ROOT/'stock_AAPL_prepared.csv').sort_values('Date')
    p = pd.read_csv(ROOT/'predictions.csv')
    assert len(d)==1500 and d.Date.is_unique and d.Date.notna().all()
    assert d[['Open','High','Low','Close','Volume']].notna().all().all()
    assert len(p)==1329 and not p.duplicated(['Date','Model','Split']).any()
    assert set(p.Model)==set(MODELS) and set(p.Split)=={'validation','test'}
    dates=d.Date.tolist(); nxt=dict(zip(dates,dates[1:])); ret=d.set_index('Date').Return
    assert p.Date.map(nxt).eq(p.Target_Date).all()
    assert np.allclose(p.Target_Date.map(ret),p.Target_Next_Return,rtol=1e-10,atol=1e-12)
    assert np.isfinite(p.Predicted_Return).all()
    sessions=[]
    for row in d.to_dict('records'):
        props={k:(None if pd.isna(row[c]) else int(row[c]) if c=='Volume' else float(row[c])) for c,k in MAP.items()}
        # Alias exigés dans la section 9.2 ; noms OWL également conservés.
        props.update(RSI=props['rsi14'],volatility=props['volatility20'],marketDirection=row['Market_Direction'],absoluteReturn=None if pd.isna(row['Absolute_Return']) else float(row['Absolute_Return']))
        sessions.append({'id':'AAPL:'+row['Date'],'date':row['Date'],'props':props})
    edges=[{'a':'AAPL:'+a,'b':'AAPL:'+b} for a,b in nxt.items()]
    predictions=[{'id':f"AAPL:{r.Date}:{MODELS[r.Model]}:{r.Split}",'session':'AAPL:'+r.Date,'model':MODELS[r.Model],'date':r.Date,'target':r.Target_Date,'predicted':float(r.Predicted_Return),'actual':float(r.Target_Next_Return),'split':r.Split} for r in p.itertuples(index=False)]
    models=[{'id':v,'name':k,'modelName':k,'metrics':[]} for k,v in MODELS.items()]; lookup={m['name']:m for m in models}
    for split,f in [('Validation','model_comparison.csv'),('Test','test_results.csv')]:
        for name,row in pd.read_csv(ROOT/f,index_col=0).iterrows():
            for metric in ['MAE','RMSE','R2']:
                lookup[name]['metrics'].append(f'{split}_{metric}={row[metric]:.6f}')
    return sessions,edges,predictions,models

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--check-only',action='store_true'); args=parser.parse_args()
    sessions,edges,predictions,models=prepare()
    print(f'Données vérifiées : {len(sessions)} séances, {len(edges)} liens temporels, {len(predictions)} prédictions, {len(models)} modèles.')
    if args.check_only: return
    from neo4j import GraphDatabase
    uri=os.getenv('NEO4J_URI') or input('URI Neo4j [bolt://localhost:7687] : ').strip() or 'bolt://localhost:7687'
    user=os.getenv('NEO4J_USER') or input('Utilisateur [neo4j] : ').strip() or 'neo4j'
    password=os.getenv('NEO4J_PASSWORD') or getpass.getpass('Mot de passe Neo4j : ')
    db=os.getenv('NEO4J_DATABASE','neo4j')
    with GraphDatabase.driver(uri,auth=(user,password)) as driver:
        driver.verify_connectivity()
        with driver.session(database=db) as s:
            def run(q,**p): return s.run(q,**p).data()
            for label,key in [('Company','ticker'),('Sector','name'),('Market','name'),('TradingSession','id'),('Prediction','id'),('PredictionModel','id')]:
                run(f'CREATE CONSTRAINT {label.lower()}_unique IF NOT EXISTS FOR (n:{label}) REQUIRE n.{key} IS UNIQUE')
            run('''MERGE (c:Company {ticker:'AAPL'}) SET c.name='Apple Inc.', c.companyName='Apple Inc.'
            MERGE (s:Sector {name:'Technology'}) SET s.sectorName='Technology'
            MERGE (m:Market {name:'NASDAQ'}) SET m.marketName='NASDAQ'
            MERGE (c)-[:BELONGS_TO]->(s) MERGE (c)-[:LISTED_ON]->(m)''')
            def batch(query,rows):
                for i in range(0,len(rows),500): run(query,rows=rows[i:i+500])
            batch('''UNWIND $rows AS r MATCH (c:Company {ticker:'AAPL'}) MERGE (s:TradingSession {id:r.id})
            SET s += r.props, s.date=date(r.date) MERGE (c)-[:HAS_SESSION]->(s)''',sessions)
            batch('''UNWIND $rows AS r MATCH (a:TradingSession {id:r.a}),(b:TradingSession {id:r.b}) MERGE (a)-[:NEXT_SESSION]->(b)''',edges)
            batch('''UNWIND $rows AS r MERGE (m:PredictionModel {id:r.id}) SET m.name=r.name,m.modelName=r.modelName,m.evaluationMetric=r.metrics''',models)
            batch('''UNWIND $rows AS r MATCH (s:TradingSession {id:r.session}),(m:PredictionModel {id:r.model})
            MERGE (p:Prediction {id:r.id}) SET p.predictedReturn=r.predicted,p.actualReturn=r.actual,p.predictionDate=date(r.date),p.targetDate=date(r.target),p.split=r.split
            MERGE (s)-[:HAS_PREDICTION]->(p) MERGE (p)-[:GENERATED_BY]->(m)''',predictions)
            nodes=run('MATCH (n) UNWIND labels(n) AS label RETURN label,count(*) AS total ORDER BY label')
            rels=run('MATCH ()-[r]->() RETURN type(r) AS relation,count(*) AS total ORDER BY relation')
            print('Nœuds :',nodes); print('Relations :',rels)
            expected={'Company':1,'Sector':1,'Market':1,'TradingSession':1500,'Prediction':1329,'PredictionModel':3}
            er={'BELONGS_TO':1,'LISTED_ON':1,'HAS_SESSION':1500,'NEXT_SESSION':1499,'HAS_PREDICTION':1329,'GENERATED_BY':1329}
            assert {r['label']:r['total'] for r in nodes}==expected, 'Comptages inattendus : utiliser une base dédiée vide ou vérifier les données existantes.'
            assert {r['relation']:r['total'] for r in rels}==er, 'Comptages des relations inattendus.'
            print('Validation des comptages réussie : 2835 nœuds, 5659 relations.')
if __name__=='__main__': main()
