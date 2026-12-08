from pathlib import Path
from datetime import datetime,timezone,timedelta
import uuid,logging,math,os,re
import pandas as pd
from flask import Flask,request,jsonify,send_file,g
from flask_cors import CORS
from app.models.db import db,WaterSample,User
from werkzeug.security import generate_password_hash,check_password_hash
from itsdangerous import URLSafeTimedSerializer, BadSignature, SignatureExpired
from functools import wraps
from sqlalchemy import text as sql_text
from sqlalchemy.exc import IntegrityError
from app.services.ml_service import ml,FEATURES,DATA
from app.services.report_service import make_report
ROOT=Path(__file__).resolve().parent
(ROOT/'database').mkdir(parents=True,exist_ok=True)
app=Flask(__name__); app.config['SECRET_KEY']=os.environ.get('AQUAGUARD_SECRET_KEY','dev-only-change-this-secret-before-deployment'); app.config['SQLALCHEMY_DATABASE_URI']=f"sqlite:///{(ROOT/'database'/'aquaguard.sqlite3').as_posix()}"; app.config['SQLALCHEMY_TRACK_MODIFICATIONS']=False
CORS(app,resources={r'/api/*':{'origins':['http://localhost:5173','http://127.0.0.1:5173']}}); db.init_app(app); logging.basicConfig(level=logging.INFO)
with app.app_context():
 db.create_all()
 # Backward-compatible migration for databases created by v1.0.
 cols={row[1] for row in db.session.execute(sql_text('PRAGMA table_info(water_sample)')).all()}
 if 'owner_id' not in cols: db.session.execute(sql_text('ALTER TABLE water_sample ADD COLUMN owner_id INTEGER REFERENCES user(id)')); db.session.commit()
serializer=URLSafeTimedSerializer(app.config['SECRET_KEY'],salt='aquaguard-auth-v1')
def issue_token(user): return serializer.dumps({'uid':user.id,'email':user.email})
def require_auth(fn):
 @wraps(fn)
 def wrapped(*args,**kwargs):
  token=(request.headers.get('Authorization') or '').removeprefix('Bearer ').strip()
  if not token:return err('Please sign in to continue.',401)
  try: payload=serializer.loads(token,max_age=60*60*12)
  except SignatureExpired:return err('Your session expired. Please sign in again.',401)
  except BadSignature:return err('Invalid session. Please sign in again.',401)
  g.current_user=db.session.get(User,int(payload.get('uid',0)))
  if not g.current_user:return err('Account not found. Please sign in again.',401)
  return fn(*args,**kwargs)
 return wrapped

def err(msg,code=400): return jsonify({'success':False,'error':msg}),code
def sample_json(s): return {'sample_id':s.sample_id,'timestamp':s.created_at.isoformat(),'measurements':s.measurements,'prediction':s.prediction,'label':'POTABLE' if s.prediction==1 else 'NON-POTABLE','model_name':s.model_name,'model_version':s.model_version,'score':s.score,'potable_score':s.potable_score,'report_available':bool(s.report_path)}
def get_sample(sid): return WaterSample.query.filter_by(sample_id=sid,owner_id=g.current_user.id).first()
@app.post('/api/auth/register')
def register():
 body=request.get_json(silent=True) or {}
 email=str(body.get('email','')).strip().lower()
 password=str(body.get('password',''))
 name=str(body.get('name','')).strip()
 if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email): return err('Enter a valid email address.')
 if len(email)>254: return err('Email address is too long.')
 if len(password)<10: return err('Use a password with at least 10 characters.')
 if len(password)>256: return err('Password is too long.')
 if not re.search(r'[A-Za-z]',password) or not re.search(r'\d',password): return err('Password must include at least one letter and one number.')
 if not name: return err('Enter your full name.')
 if len(name)>100: return err('Name must be 100 characters or fewer.')
 if User.query.filter_by(email=email).first(): return err('An account with this email already exists. Please sign in instead.',409)
 user=User(email=email,password_hash=generate_password_hash(password),display_name=name)
 try:
  db.session.add(user); db.session.commit()
 except IntegrityError:
  db.session.rollback()
  return err('An account with this email already exists. Please sign in instead.',409)
 except Exception:
  db.session.rollback()
  app.logger.exception('Account registration failed')
  return err('Could not create your account. Check the backend terminal and try again.',500)
 return jsonify({'success':True,'token':issue_token(user),'user':{'email':user.email,'name':user.display_name}}),201
@app.post('/api/auth/login')
def login():
 body=request.get_json(silent=True) or {}
 email=str(body.get('email','')).strip().lower()
 password=str(body.get('password',''))
 if not email or not password: return err('Enter both your email address and password.')
 user=User.query.filter_by(email=email).first()
 if not user or not check_password_hash(user.password_hash,password): return err('Email or password is incorrect.',401)
 return jsonify({'success':True,'token':issue_token(user),'user':{'email':user.email,'name':user.display_name}})
@app.get('/api/auth/me')
@require_auth
def me(): return jsonify({'success':True,'user':{'email':g.current_user.email,'name':g.current_user.display_name}})
@app.get('/api/health')
def health(): return jsonify({'success':True,'status':'running','model_loaded':ml.model is not None,'model_name':ml.name,'version':ml.version})
@app.post('/api/predict')
@require_auth
def predict():
 body=request.get_json(silent=True) or {}; values=body.get('measurements',body); missing=[f for f in FEATURES if f not in values or values[f] is None or values[f]=='']
 if missing:return err('Missing required measurements: '+', '.join(missing))
 try:
  clean={f:float(values[f]) for f in FEATURES}
  if not all(math.isfinite(v) for v in clean.values()):return err('Measurements must be finite numbers')
  if any(abs(v)>1e7 for v in clean.values()):return err('Measurement outside supported numeric range')
  pred,score,p1=ml.predict(clean); sid='AQ-'+datetime.now(timezone.utc).strftime('%Y%m%d')+'-'+uuid.uuid4().hex[:8].upper()
  s=WaterSample(sample_id=sid,measurements=clean,prediction=pred,model_name=ml.name,model_version=ml.version,score=score,potable_score=p1,owner_id=g.current_user.id); db.session.add(s); db.session.commit()
  explanation=ml.explain(clean); report=make_report(s,explanation); s.report_path=str(report); db.session.commit()
  return jsonify({'success':True,'sample':sample_json(s),'explanation':explanation,'report_url':f'/api/report/{sid}'}),201
 except (ValueError,TypeError) as e:return err(f'Invalid measurement: {e}')
 except Exception:app.logger.exception('Prediction failed');return err('Prediction could not be completed. Check model training and server logs.',500)
@app.get('/api/explain/<sid>')
@require_auth
def explain(sid):
 s=get_sample(sid)
 if not s:return err('Sample not found',404)
 return jsonify({'success':True,'sample_id':sid,'explanation':ml.explain(s.measurements)})
@app.get('/api/analytics')
def analytics():
 df=pd.read_csv(DATA); counts=df.Potability.value_counts().sort_index()
 return jsonify({'success':True,'source':'uploaded training dataset','rows':len(df),'columns':len(df.columns),'duplicates':int(df.duplicated().sum()),'missing':{k:int(v) for k,v in df.isna().sum().items()},'class_counts':{'non_potable':int(counts.get(0,0)),'potable':int(counts.get(1,0))},'statistics':df[FEATURES].describe().replace({float('nan'):None}).to_dict(),'correlation':df.corr(numeric_only=True).round(4).to_dict(),'class_means':df.groupby('Potability')[FEATURES].mean().round(4).to_dict(),'feature_distributions':{f:{'values':df[f].dropna().tolist(),'potability':df.loc[df[f].notna(),'Potability'].astype(int).tolist()} for f in FEATURES}})
@app.get('/api/analytics/features')
def feature_analytics():
 df=pd.read_csv(DATA);return jsonify({'success':True,'features':{f:{'values':df[f].dropna().tolist(),'potability':df.loc[df[f].notna(),'Potability'].astype(int).tolist()} for f in FEATURES}})
@app.get('/api/models/performance')
def performance():
 if not ml.evaluation:return err('Model evaluation artifacts are missing. Train the model first.',503)
 return jsonify({'success':True,'evaluation':ml.evaluation})
@app.get('/api/history')
@require_auth
def history():
 q=WaterSample.query.filter_by(owner_id=g.current_user.id); label=request.args.get('prediction'); search=request.args.get('search','').strip()
 if label in ('0','1'):q=q.filter_by(prediction=int(label))
 if search:q=q.filter(WaterSample.sample_id.ilike(f'%{search}%'))
 try:
  start=request.args.get('start'); end=request.args.get('end')
  if start:q=q.filter(WaterSample.created_at>=datetime.fromisoformat(start))
  if end:q=q.filter(WaterSample.created_at<=datetime.fromisoformat(end)+timedelta(days=1))
 except ValueError:return err('Invalid date filter')
 return jsonify({'success':True,'samples':[sample_json(s) for s in q.order_by(WaterSample.created_at.desc()).limit(500).all()]})
@app.get('/api/history/<sid>')
@require_auth
def history_detail(sid):
 s=get_sample(sid)
 if not s:return err('Sample not found',404)
 return jsonify({'success':True,'sample':sample_json(s),'explanation':ml.explain(s.measurements)})
@app.delete('/api/history/<sid>')
@require_auth
def delete(sid):
 s=get_sample(sid)
 if not s:return err('Sample not found',404)
 if s.report_path:
  try:Path(s.report_path).unlink(missing_ok=True)
  except OSError:app.logger.warning('Could not remove report')
 db.session.delete(s);db.session.commit();return jsonify({'success':True,'deleted':sid})
@app.get('/api/report/<sid>')
@require_auth
def report(sid):
 s=get_sample(sid)
 if not s:return err('Sample not found',404)
 if not s.report_path or not Path(s.report_path).exists():
  try:s.report_path=str(make_report(s,ml.explain(s.measurements)));db.session.commit()
  except Exception:app.logger.exception('PDF failed');return err('Report generation failed',500)
 return send_file(s.report_path,as_attachment=True,download_name=f'AquaGuard-{sid}.pdf',mimetype='application/pdf')
@app.post('/api/compare')
@require_auth
def compare():
 ids=(request.get_json(silent=True) or {}).get('sample_ids',[])
 if len(ids)<2 or len(ids)>10:return err('Select between 2 and 10 samples')
 samples=[get_sample(x) for x in ids]
 if any(s is None for s in samples):return err('One or more sample IDs were not found',404)
 return jsonify({'success':True,'samples':[sample_json(s) for s in samples]})
if __name__=='__main__':app.run(host='127.0.0.1',port=5000,debug=False)
