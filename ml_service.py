from pathlib import Path
import joblib, pandas as pd
ROOT=Path(__file__).resolve().parents[3]
MODEL_DIR=ROOT/'backend'/'saved_models'
DATA=ROOT/'dataset'/'water_potability.csv'
FEATURES=['ph','Hardness','Solids','Chloramines','Sulfate','Conductivity','Organic_carbon','Trihalomethanes','Turbidity']
class MLService:
 def __init__(self):
  self.bundle_path=MODEL_DIR/'model_bundle.joblib'; self.eval_path=MODEL_DIR/'evaluation.json'; self.model=None; self.name='Not trained'; self.version='1.0.0'; self.evaluation={}; self.load()
 def load(self):
  if self.bundle_path.exists():
   b=joblib.load(self.bundle_path); self.model=b['model']; self.name=b['name']; self.version=b.get('version','1.0.0')
  if self.eval_path.exists(): self.evaluation=__import__('json').loads(self.eval_path.read_text())
 def predict(self,values):
  if self.model is None: raise RuntimeError('Model is not trained. Run python backend/ml/train.py first.')
  x=pd.DataFrame([{k:float(values[k]) for k in FEATURES}],columns=FEATURES); pred=int(self.model.predict(x)[0]); probs=self.model.predict_proba(x)[0]
  return pred,float(probs[pred]),float(probs[1])
 def explain(self,values):
  if self.model is None: raise RuntimeError('Model is not trained')
  med=pd.read_csv(DATA)[FEATURES].median(numeric_only=True); base=pd.DataFrame([{k:float(values[k]) for k in FEATURES}]); base_p=float(self.model.predict_proba(base)[0,1]); out=[]
  for f in FEATURES:
   changed=base.copy(); changed.loc[0,f]=float(med[f]); new_p=float(self.model.predict_proba(changed)[0,1]); delta=base_p-new_p
   out.append({'feature':f,'value':float(values[f]),'baseline_value':float(med[f]),'contribution':float(delta),'direction':'increases model potable score' if delta>0 else 'decreases model potable score' if delta<0 else 'no measured change'})
  out.sort(key=lambda z:abs(z['contribution']),reverse=True)
  return {'method':'One-feature-at-a-time median replacement (local sensitivity analysis; not SHAP or causal attribution)','base_potable_score':base_p,'contributions':out,'top_features':out[:5]}
ml=MLService()
