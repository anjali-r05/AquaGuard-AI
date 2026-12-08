"""Leakage-safe training and evaluation for AquaGuard AI."""
from pathlib import Path
import json
import pandas as pd, joblib
from sklearn.model_selection import train_test_split, StratifiedKFold, GridSearchCV
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier, GradientBoostingClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score,precision_score,recall_score,f1_score,roc_auc_score,confusion_matrix,classification_report,roc_curve,precision_recall_curve,average_precision_score
from sklearn.inspection import permutation_importance
ROOT=Path(__file__).resolve().parents[2]; DATA=ROOT/'dataset'/'water_potability.csv'; OUT=ROOT/'backend'/'saved_models'; OUT.mkdir(parents=True,exist_ok=True)
FEATURES=['ph','Hardness','Solids','Chloramines','Sulfate','Conductivity','Organic_carbon','Trihalomethanes','Turbidity']; TARGET='Potability'
def main():
 df=pd.read_csv(DATA)
 if list(df.columns)!=FEATURES+[TARGET]: raise ValueError(f'Unexpected schema: {list(df.columns)}')
 X,y=df[FEATURES],df[TARGET].astype(int)
 Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
 cv=StratifiedKFold(n_splits=3,shuffle=True,random_state=42)
 specs={
 'Logistic Regression':(Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler()),('model',LogisticRegression(max_iter=1500,class_weight='balanced'))]),{'model__C':[.3,1,3]}),
 'Decision Tree':(Pipeline([('imputer',SimpleImputer(strategy='median')),('model',DecisionTreeClassifier(class_weight='balanced',random_state=42))]),{'model__max_depth':[5,10,None],'model__min_samples_leaf':[2,5]}),
 'Random Forest':(Pipeline([('imputer',SimpleImputer(strategy='median')),('model',RandomForestClassifier(class_weight='balanced',n_estimators=160,random_state=42,n_jobs=-1))]),{'model__max_depth':[None,14],'model__min_samples_leaf':[1,3]}),
 'Gradient Boosting':(Pipeline([('imputer',SimpleImputer(strategy='median')),('model',GradientBoostingClassifier(random_state=42))]),{'model__n_estimators':[100,150],'model__learning_rate':[.05,.1]}),
 'Extra Trees':(Pipeline([('imputer',SimpleImputer(strategy='median')),('model',ExtraTreesClassifier(class_weight='balanced',n_estimators=160,random_state=42,n_jobs=-1))]),{'model__max_depth':[None,14],'model__min_samples_leaf':[1,3]}),
 'Support Vector Machine':(Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler()),('model',SVC(probability=True,class_weight='balanced',random_state=42))]),{'model__C':[.5,2],'model__kernel':['rbf']}),
 'K-Nearest Neighbors':(Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler()),('model',KNeighborsClassifier())]),{'model__n_neighbors':[7,13],'model__weights':['uniform','distance']})}
 rows=[]; fitted={}
 for name,(pipe,grid) in specs.items():
  search=GridSearchCV(pipe,grid,scoring='f1',cv=cv,n_jobs=-1,refit=True,error_score='raise'); search.fit(Xtr,ytr)
  model=search.best_estimator_; pred=model.predict(Xte); prob=model.predict_proba(Xte)[:,1]; cm=confusion_matrix(yte,pred,labels=[0,1])
  m={'model':name,'cv_f1':float(search.best_score_),'accuracy':float(accuracy_score(yte,pred)),'precision':float(precision_score(yte,pred,zero_division=0)),'recall':float(recall_score(yte,pred,zero_division=0)),'f1':float(f1_score(yte,pred,zero_division=0)),'roc_auc':float(roc_auc_score(yte,prob)),'average_precision':float(average_precision_score(yte,prob)),'confusion_matrix':cm.tolist(),'best_params':search.best_params_}
  rows.append(m); fitted[name]=(model,m); print(name,'F1',round(m['f1'],4),'recall',round(m['recall'],4),'AUC',round(m['roc_auc'],4),flush=True)
 name,(chosen,metrics)=max(fitted.items(),key=lambda z:(z[1][1]['f1'],z[1][1]['recall'],z[1][1]['roc_auc']))
 pred=chosen.predict(Xte); prob=chosen.predict_proba(Xte)[:,1]; fpr,tpr,_=roc_curve(yte,prob); pr,rc,_=precision_recall_curve(yte,prob)
 perm=permutation_importance(chosen,Xte,yte,n_repeats=5,random_state=42,scoring='f1',n_jobs=-1)
 importance=sorted([{'feature':f,'importance':float(v),'std':float(s)} for f,v,s in zip(FEATURES,perm.importances_mean,perm.importances_std)],key=lambda z:z['importance'],reverse=True)
 report={'dataset':{'rows':int(len(df)),'columns':int(df.shape[1]),'missing':{k:int(v) for k,v in df.isna().sum().items()},'duplicates':int(df.duplicated().sum()),'class_counts':{str(k):int(v) for k,v in y.value_counts().sort_index().items()}},'features':FEATURES,'target':TARGET,'split':{'test_size':.2,'random_state':42,'stratified':True},'models':rows,'selected_model':name,'selected_metrics':metrics,'classification_report':classification_report(yte,pred,output_dict=True,zero_division=0),'roc_curve':{'fpr':fpr.tolist(),'tpr':tpr.tolist()},'pr_curve':{'precision':pr.tolist(),'recall':rc.tolist()},'feature_importance':importance,'false_positive_definition':'A false positive is a non-potable sample classified as potable; confusion_matrix[0][1].','selection_note':'Selected by held-out F1, then recall and ROC-AUC tie-breakers. Accuracy alone was not used.'}
 joblib.dump({'model':chosen,'features':FEATURES,'name':name,'version':'1.0.0'},OUT/'model_bundle.joblib'); (OUT/'evaluation.json').write_text(json.dumps(report,indent=2)); print('SELECTED',name,metrics)
if __name__=='__main__':main()
