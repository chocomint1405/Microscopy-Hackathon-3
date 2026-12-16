from pathlib import Path
import pandas as pd,numpy as np,sys
from scipy.stats import spearmanr
out=(Path(__file__).resolve().parent/'locked').parent/'results'
sys.path.insert(0,str(out.parent/'locked'))
from sem_io import layout,label
paths,regs=layout(Path(sys.argv[1]))
r=pd.read_csv('roi.csv')
pack=np.load(out/'follow_packed.npy',mmap_mode='r')
est=pd.read_csv(out/'follow_estimates.csv')
est=est[(est.seed==17)&est.train.str.contains('|',regex=False)].set_index('roi')
rows=[];cells=[]
for t in r.itertuples():
 ref=label(paths,t.roi)
 small=ref.reshape(256,4,256,4).mean((1,3))>=.5
 for n,b in enumerate('ABC'):
  pred=np.unpackbits(pack[est.loc[t.roi,'idx'],n]).reshape(256,256).astype(bool)
  large=np.repeat(np.repeat(pred,4,axis=0),4,axis=1)
  if t.id==7:
   for y in (0,512):
    for x in (0,512):
     m=large[y:y+512,x:x+512];g=ref[y:y+512,x:x+512]
     cells.append(dict(branch=b,x=x,y=y,FP=100*(m&~g).mean(),FN=100*(~m&g).mean(),truth=100*g.mean()))
  if t.branch==b:
   for grid,p,g in [(1024,large,ref),(256,pred,small)]:
    rows.append(dict(roi=t.roi,grid=grid,err=100*abs(p.mean()-g.mean()),iou=(p&g).sum()/(p|g).sum()))
q=pd.DataFrame(cells);print(q[(q.x==0)&(q.y==512)])
q.to_csv('quadrants.csv',index=False)
e=pd.DataFrame(rows);print(e.groupby('grid')[['err','iou']].mean());e.to_csv('grid_eval.csv',index=False)
v=[]
for k in ['risk','gate','s','d','confidence']:
 for m in ['err_B','err_base','err_final']:
  v.append(dict(score=k,target=m,spearman=spearmanr(r[k],r[m]).statistic))
pd.DataFrame(v).to_csv('spearman.csv',index=False)
print((5.632893-2.851788)/(5.632893-1.896715))