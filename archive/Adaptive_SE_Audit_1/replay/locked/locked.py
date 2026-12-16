"""Read-only v3 inference. Verify parameter and source digests before running a batch."""
from pathlib import Path
import hashlib,json
import numpy as np
import cv2 as cv
from scipy.special import expit
from models import base,combine,fixed,desc,mask
from estimates import subset
from selection import Rule,decide
from threadpoolctl import threadpool_limits
HOME=Path(__file__).resolve().parent
RULE=Rule('adaptive',gap=10.,cut=5.,C=1.,block='no_texture')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def verify():
    m=HOME/'lock.json'
    if sha(m)!=(HOME/'lock.sha256').read_text().strip():raise ValueError('Manifest mismatch')
    doc=json.loads(m.read_text())
    for name,h in doc['sha256'].items():
        if sha(HOME/name)!=h:raise ValueError('Changed file '+name)
    return doc
def load_weights(held=None):
    cfg=verify()
    name='external' if held is None else 'except_'+held
    info=cfg['models'][name]
    assert (held is None and len(info['training_specimens'])==3) or (held is not None and held not in info['training_specimens'])
    with np.load(HOME/(name+'.npz'),allow_pickle=False) as z:
        return {k:z[k] for k in z.files}
def posterior(w,arr,paired):
    prefix='pair_' if paired else 'low_'
    x=subset(arr,'no_texture',paired).copy()
    x-=w[prefix+'mean'].astype(x.dtype)
    x/=w[prefix+'scale'].astype(x.dtype)
    return expit((x@w[prefix+'coef'].T+w[prefix+'intercept']).ravel())
def infer(weights,bse_low,get_se):
    if bse_low.shape!=(1024,1024) or not np.isfinite(bse_low).all():raise ValueError('Need finite 1024x1024 inputs')
    with threadpool_limits(limits=1):
        x=base(bse_low)
        a=fixed([x]);b=posterior(weights,x,False)
        fa=desc(a);fb=desc(b)
        branch,accepted=decide(fa['fraction'],fb['fraction'],fa['sensitivity'],RULE)
        assert accepted
        if branch=='Cpair':
            z=get_se()
            if z.shape!=bse_low.shape or not np.isfinite(z).all():raise ValueError('Invalid SE')
            y=posterior(weights,combine([x,base(z)]),True)
        else:y=a if branch=='A' else b
        pred=mask(y)
    return pred,dict(branch=branch,se=int(branch=='Cpair'),prediction_fraction=float(pred.mean()),
        A=float(fa['fraction']),B=float(fb['fraction']),gap_pp=float(100*abs(fa['fraction']-fb['fraction'])),
        sensitivity_pp=float(fa['sensitivity']))
