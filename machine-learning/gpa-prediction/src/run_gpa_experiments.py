# GPA regression experiment runner
# Run from this folder after placing the coded workbook in data/:
# python src/run_gpa_experiments.py
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.model_selection import train_test_split, KFold, cross_validate
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor, HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.base import clone
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'results'; OUT.mkdir(exist_ok=True)
df=pd.read_excel(ROOT/'data/02_processed_dataset_harmonized_coded.xlsx'); y=df.GPA.astype(float)
course=[c for c in df if isinstance(c,str) and c.rsplit('_',1)[-1] in list('12345678')]
sets={'After_Semester_6':[c for c in course if int(c.rsplit('_',1)[-1])<=6],'After_Semester_7':[c for c in course if int(c.rsplit('_',1)[-1])<=7]}
models={
'Dummy_Mean':DummyRegressor(strategy='mean'),
'Linear_Regression':Pipeline([('imputer',SimpleImputer(strategy='median')),('scaler',StandardScaler()),('model',LinearRegression())]),
'Ridge':Pipeline([('imputer',SimpleImputer(strategy='median')),('scaler',StandardScaler()),('model',Ridge(alpha=1.0))]),
'Random_Forest':Pipeline([('imputer',SimpleImputer(strategy='median')),('model',RandomForestRegressor(n_estimators=60,min_samples_leaf=3,max_features=.8,n_jobs=1,random_state=42))]),
'Gradient_Boosting':Pipeline([('imputer',SimpleImputer(strategy='median')),('model',GradientBoostingRegressor(n_estimators=80,learning_rate=.05,max_depth=2,loss='huber',random_state=42))]),
'Hist_Gradient_Boosting':Pipeline([('imputer',SimpleImputer(strategy='median')),('model',HistGradientBoostingRegressor(max_iter=80,learning_rate=.05,max_leaf_nodes=10,l2_regularization=1.,random_state=42))])}
rows=[]; cv=KFold(n_splits=3,shuffle=True,random_state=42)
for cutoff,cols in sets.items():
 for policy in ['keep_zero','zero_as_missing']:
  X=df[cols].astype(float).copy()
  if policy=='zero_as_missing': X=X.mask(X==0,np.nan)
  Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42)
  for name,model in models.items():
   scores=cross_validate(clone(model),Xtr,ytr,cv=cv,scoring={'mae':'neg_mean_absolute_error','rmse':'neg_root_mean_squared_error','r2':'r2'},n_jobs=1)
   fitted=clone(model).fit(Xtr,ytr); pred=fitted.predict(Xte)
   rows.append({'cutoff':cutoff,'zero_policy':policy,'model':name,'n_features':len(cols),'n_train':len(Xtr),'n_test':len(Xte),'cv_mae':-scores['test_mae'].mean(),'cv_rmse':-scores['test_rmse'].mean(),'cv_r2':scores['test_r2'].mean(),'test_mae':mean_absolute_error(yte,pred),'test_rmse':mean_squared_error(yte,pred)**.5,'test_r2':r2_score(yte,pred)})
pd.DataFrame(rows).to_csv(OUT/'model_comparison.csv',index=False)
print(pd.DataFrame(rows).sort_values('cv_rmse').head(10).to_string(index=False))
print('Exploratory only: verify target formula/timing and zero semantics before prospective claims.')
