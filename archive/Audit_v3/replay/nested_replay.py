from pathlib import Path
import numpy as np,pandas as pd
from itertools import product
out=(Path(__file__).resolve().parent/'locked').parent/'results'
read=lambda n:pd.read_csv(out/(n+'.csv'),float_precision='round_trip')
r=pd.read_csv('roi.csv',float_precision='round_trip').set_index('roi')
full=read('estimates')
data=pd.concat([full[(full.block=='all')&(full.C==1)],read('follow_estimates')],ignore_index=True)
d={(t.seed,t.train,t.block,t.roi):t for t in data.itertuples()}
check=read('follow_choices').set_index(['seed','outer','method'])
spec=sorted(set(r.spec));gt=r['gt'].to_dict();ex=r.extra.to_dict()
def eval_rule(z,dl,sl):
 reg='B' if 100*abs(z.A-z.B)<=dl else ('A' if z.sA<=sl else 'Cpair')
 return reg,abs(100*getattr(z,reg)-gt[z.roi])
rows=[];logs=[]
for seed,hold in product(range(20),spec):
 tr=sorted(set(spec)-{hold})
 valid=[(next(u for u in tr if u!=v),k) for k,v in r.spec.items() if v in tr]
 assert len(valid)==8 and all(hold not in pair[0] for pair in valid)
 rules=[]
 for block,g,s in product(['all','no_texture'],[5,7.5,8,9,10,11,12,12.5,15,20],[4,5,6]):
  vals=[eval_rule(d[seed,train,block,k],g,s) for train,k in valid]
  rules.append((np.mean([e for b,e in vals]),sum(ex[k] for (_,k),(b,e) in zip(valid,vals) if b=='Cpair'),g,s,block))
 for mode in ['feature_and_gate','feature_choice','reduced_nested','reduced_fixed']:
  eligible=[ru for ru in rules if (mode not in ('feature_choice','reduced_fixed') or ru[2:4]==(10,5)) and (mode not in ('reduced_fixed','reduced_nested') or ru[4]=='no_texture')]
  mae,cost,g,s,block=min(eligible)
  chosen=f'adaptive|{g:g}|{s:g}|1|{block}'
  assert check.loc[(seed,hold,mode),'variant']==chosen
  logs.append(dict(seed=seed,hold=hold,mode=mode,variant=chosen,n=len(eligible),inner_mae=mae,ties=sum(z[:2]==(mae,cost) for z in eligible)))
  for k in r[r.spec==hold].index:
   z=d[seed,'|'.join(tr),block,k];b,e=eval_rule(z,g,s)
   alt=abs(100*z.B-gt[k]) if b=='Cpair' else e
   rows.append(dict(seed=seed,hold=hold,mode=mode,roi=k,branch=b,error=e,noSE_B=alt,gain=alt-e,wrong=int(e>5),se=int(b=='Cpair')))
t=pd.DataFrame(rows)
u=t.groupby(['mode','seed']).agg(mae=('error','mean'),nose=('noSE_B','mean'),gain=('gain','mean'),wrong=('wrong','sum'),se=('se','sum')).reset_index()
v=read('follow_summary')
for z in u.itertuples():
 row=v[(v.method==z.mode)&(v.seed==z.seed)].iloc[0]
 assert np.isclose(z.mae,row.mae_pp) and row.wrong==z.wrong and row.se==z.se
print(u.query('seed==17').to_string(index=False))
print(u.groupby('mode').gain.agg(['min','max','mean',lambda x:sum(x<0),lambda x:sum(x>0)]))
t.to_csv('nested_replay.csv',index=False);u.to_csv('nested_by_seed.csv',index=False);pd.DataFrame(logs).to_csv('nested_selections.csv',index=False)
print('Verified',len(logs),'inner selections')
