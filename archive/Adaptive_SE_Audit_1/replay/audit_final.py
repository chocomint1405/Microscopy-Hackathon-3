from pathlib import Path
import numpy as np,pandas as pd, sys
from scipy.stats import spearmanr
from itertools import product
lock=(Path(__file__).resolve().parent/'locked')
sys.path.insert(0,str(lock))
from locked import load_weights,posterior
from models import base,combine,fixed,desc
from sem_io import layout,label,cost
from estimates import image
from threadpoolctl import threadpool_limits
threadpool_limits(limits=1)
out=lock.parent/'results'
data=Path(sys.argv[1])
paths,regs=layout(data)
read=lambda n:pd.read_csv(out/(n+'.csv'),float_precision='round_trip')
est=read('follow_estimates')
est=est[est.train.str.contains('|',regex=False)]
packed=np.load(out/'follow_packed.npy',mmap_mode='r')
sp=sorted({r['specimen'] for r in regs.values()})
ref={k:label(paths,k) for k in regs}
id0='Q980_0h_WC_Overview_Nital'
rows=[]
for n,k in enumerate(sorted(regs)):
 spec=regs[k]['specimen'];train=sorted(set(sp)-{spec});w=load_weights(spec)
 bse,se=[image(paths,k,ch+'_low') for ch in ['bse','se']]
 if not n: print(bse.dtype,bse.min(),bse.max(),flush=True)
 x,z=base(bse),base(se)
 a,b,c=fixed([x]),posterior(w,x,False),posterior(w,combine([x,z]),True)
 triplet=[a,b,c]
 actual=est[(est.roi==k)&(est.seed==17)].iloc[0]
 assert actual.train=='|'.join(train)
 assert np.array_equal(packed[actual.idx],np.stack([np.packbits(v>.5) for v in triplet]))
 gt=ref[k]
 low=cost(regs[k],'bse_low');extra=cost(regs[k],'se_low')
 d=100*abs(desc(a)['fraction']-desc(b)['fraction']);s=desc(a)['sensitivity']
 branch='B' if d<=10 else ('A' if s<=5 else 'C')
 row=dict(id=n+1,roi=k,spec=spec,low=low,extra=extra,gt=gt.mean()*100,d=d,s=s,branch=branch,risk=max(d/10,s/5),gate=min(d/10,s/5))
 row['confidence']=1/(1+row['risk'])
 row['train_mean']=np.mean([g.mean()*100 for t,g in ref.items() if regs[t]['specimen'] in train])
 row['err_train']=abs(row['train_mean']-row['gt'])

 for nm,mask in zip('ABC',[np.repeat(np.repeat((p>.5).reshape(256,256),4,0),4,1) for p in triplet]):
  tp=(mask&gt).sum();fp=(mask&~gt).sum();fn=(~mask&gt).sum()
  row.update({nm:mask.mean()*100,'iou_'+nm:tp/(tp+fp+fn),'fp_'+nm:100*fp/gt.size,'fn_'+nm:100*fn/gt.size,'err_'+nm:abs(mask.mean()-gt.mean())*100})
  if k==id0 and nm=='C':
   pix=np.zeros((*gt.shape,3),dtype='uint8');pix[mask&gt]=[188,208,216];pix[mask&~gt]=[226,112,40];pix[~mask&gt]=[29,117,184]
   np.save('map.npy',pix)
 row['err_final']=row['err_'+branch];row['err_base']=row['err_'+('B' if branch=='C' else branch)]
 rows.append(row)
r=pd.DataFrame(rows);r.to_csv('roi.csv',index=False)
print(r[['id','d','s','branch','err_A','err_B','err_C','err_final']].round(3).to_string(index=False))
print(r[r.branch=='C'].T.to_string())
bas=np.where(r.branch=='C','B',r.branch)
def score(route):
 values=lambda pre:np.array([r.loc[j,pre+u] for j,u in enumerate(route)])
 err=values('err_');se=np.array(route)=='C'
 return dict(mae=err.mean(),iou=values('iou_').mean(),wrong=(err>5).sum(),cost=1+(r.extra*se).sum()/r.low.sum(),n_se=sum(se),peak=max(err))
results={a:score([a]*12) for a in 'ABC'}
results['train']=dict(mae=r.err_train.mean(),wrong=sum(r.err_train>5),cost=1,n_se=0,peak=r.err_train.max())
results['noSE_B']=score(bas);results['noSE_A']=score(np.where(r.d>10,'A','B'))
results['adaptive']=score(r.branch)
t=[]
for j in range(12):
 route=bas.copy();route[j]='C'
 t.append(dict(roi=r.roi[j],**score(route)))
all1=pd.DataFrame(t);all1['matched']=np.isclose(all1.cost,results['adaptive']['cost'])
all1['gain']=results['noSE_B']['mae']-all1.mae
all1.to_csv('one_SE.csv',index=False);print(all1.round(5).to_string(index=False))
all1['fold_matched']=all1.matched & (r.spec==r.spec[r.branch=='C'].iloc[0])
all1.to_csv('one_SE.csv',index=False)
for name,table in [('fold',all1[all1.fold_matched]),('matched',all1[all1.matched]),('uniform',all1)]:
 results[name]=table[['mae','iou','wrong','cost','n_se']].mean().to_dict()
 results['oracle_'+name]=table.loc[table.mae.idxmin(),['mae','iou','wrong','cost','n_se','peak']].to_dict()
for n0 in ['feature_choice','feature_and_gate','reduced_nested','v2']:
 ss=read('follow_summary' if n0!='v2' else 'summary_17')
 row=ss[(ss.method==n0)&(ss.seed==17)].iloc[0]
 results[n0]=dict(mae=row.mae_pp,iou=row.iou,wrong=row.wrong,cost=row.cost_ratio,n_se=row.se,peak=row.max_pp)

from scipy.ndimage import gaussian_filter
def metrics(m,gt):
 return (m&gt).sum()/(m|gt).sum()
ots={}
for key in regs:
 for vw in ['bse_low','bse_high']:
  y=image(paths,key,vw).astype(float)
  p1,p99=np.percentile(y,[1,99])
  z=np.clip((y-p1)/max(1e-6,p99-p1),0,1)
  cnt=np.histogram(z,128,(0,1))[0]
  freq=cnt/z.size
  w=freq.cumsum()
  lev=(np.arange(128)+.5)/128
  u=(freq*lev).cumsum()
  t=lev[np.argmax((u[-1]*w-u)**2/np.maximum(1e-12,w*(1-w)))]
  features=[abs((z>t+.04).mean()-(z>t-.04).mean()),np.std(z-gaussian_filter(z,1)),z.std()]
  for pol in [True,False]:
   m=(z>t)==pol
   ots[key,vw,pol]=(m.mean(),metrics(m,ref[key]),features)
def polarity(train,vw):
 return max([True,False],key=lambda q:np.mean([ots[k,vw,q][1] for k in train]))
items=[]
for hold in sp:
 tr=[k for k in regs if regs[k]['specimen']!=hold]
 te=[k for k in regs if k not in tr]
 lo,hi='bse_low','bse_high'
 lpol,hpol=polarity(tr,lo),polarity(tr,hi)
 ins=[];ys=[]
 for v in sorted(set(sp)-{hold}):
  pol=polarity([k for k in tr if regs[k]['specimen']!=v],lo)
  for k in tr:
   if regs[k]['specimen']!=v:continue
   pred,_,features=ots[k,lo,pol]
   ins.append(features);ys.append(abs(pred-ref[k].mean()))
 mu=np.mean(ins,0);sd=np.maximum(np.std(ins,0),1e-5)
 X=np.column_stack([np.ones(8),(np.asarray(ins)-mu)/sd])
 beta=np.linalg.solve(X.T@X+np.diag([1e-6,1,1,1]),X.T@ys)
 risk=[max(0,np.r_[1.,(np.array(ots[k,lo,lpol][2])-mu)/sd]@beta) for k in te]
 qset=np.argsort(-np.array(risk),kind='stable')[:2]
 choices=[np.flatnonzero(v) for v in product([0,1],repeat=4) if sum(v)==2]
 for mode,inds in [('low',[]),('high',range(4)),('quality',qset),('random',choices[np.random.default_rng(17).integers(len(choices))])]:
  for ind,k in enumerate(te):
   view,pol=(hi,hpol) if ind in inds else (lo,lpol)
   frac,iou,feat=ots[k,view,pol]
   items.append(dict(mode=mode,spec=hold,roi=k,view=view,bright=pol,frac=frac,iou=iou,error=100*abs(frac-ref[k].mean()),proxy=cost(regs[k],lo)+(cost(regs[k],hi) if view==hi else 0)))
df=pd.DataFrame(items)
df.to_csv('starter.csv',index=False)
for mode,g in df.groupby('mode'):
 results['otsu_'+mode]=dict(mae=g.error.mean(),wrong=(g.error>5).sum(),iou=g.iou.mean(),cost=g.proxy.sum()/r.low.sum(),n_se=0,peak=g.error.max())
for fn in ['nested','full']:
 sub=read('follow_roi' if fn=='nested' else 'outer_roi')
 sample=sub[(sub.seed==17)&(sub.method==('feature_and_gate' if fn=='nested' else 'v2'))]
 print(fn,sample[['specimen','error_pp','branch']].groupby('specimen').agg({'error_pp':'mean','branch':list}))
 assert len(sample)==12
 if fn=='nested':
  sample.to_csv('nested.csv',index=False)
print('SEED ROUTES',read('follow_roi').query('method=="reduced_fixed" and branch=="Cpair"').roi.value_counts())
for name in ['risk','gate','d','s']:
 for nm in ['err_B','err_base','err_final']:
  print(name,nm,spearmanr(r[name],r[nm]).statistic)
print('range',r[r.branch!='C'].err_final.mean())

scores=pd.DataFrame(results).T;scores.to_csv('bench.csv')
print(scores.round(5).to_string())
for name in ['risk','gate','d','s']:
 print(name,[(nm,round(float(spearmanr(r[name],r[nm]).statistic),3)) for nm in ['err_B','err_base','err_final']])
grid=[]
for d,s in product([5,7.5,8,9,10,11,12,12.5,15,20],[4,4.9,4.95,5,5.1,6,7]):
 route=np.where(r.d<=d,'B',np.where(r.s<=s,'A','C'))
 grid.append(dict(gap=d,cut=s,pattern=''.join(route),**score(route)))
pd.DataFrame(grid).to_csv('grid.csv',index=False)
print(pd.DataFrame(grid).query('gap in [8,10,12] and cut in [4.95,5,7]').round(4).to_string(index=False))
sums=read('follow_summary')
sums.to_csv('seeds.csv',index=False)
print(sums.groupby('method')[['mae_pp','wrong','se']].agg(['min','mean','max']).round(4))
read('follow_choices').to_csv('inner_choices.csv',index=False)
print('OK')
