"""Build in a fresh folder. No overwrite of frozen weights."""
from datetime import datetime,timezone
from locked import sha,HOME,RULE,posterior
from estimates import *
def freeze(root):
    if any((HOME/k).exists() for k in ('lock.json','lock.sha256','external.npz')):raise FileExistsError('Frozen directory')
    paths,regs=layout(root)
    specs=sorted({r['specimen'] for r in regs.values()})
    assert specs==['AsCast','Q980_0h_WC','Q980_9h_AC']
    doc=dict(name='Adaptive SE v3 (fixed)',rule=RULE.code(),seed=17,pixels_per_roi=4096,
      features={'BSE':12,'pair':28},models={},source_data={},versions={'python':platform.python_version(),'numpy':np.__version__,'opencv':cv.__version__,'sklearn':sklearn.__version__,'scipy':scipy.__version__},
      protocol=['Score every eligible independent specimen with external.npz trained on all 12 development ROIs. No threshold, seed or feature changes.',
      'Use 1024x1024 benchmark inputs with aligned low BSE, low SE if requested and binary reference of same target. Flag unverified provenance or overlap.',
      'Absolute area fraction error in pp. Wrong iff error >5. Macro specimen MAE and IoU, SE count and relative cost if dwell known. Report all regions.',
      'For any further views of original three specimens always exclude their specimen and label as internal.',
      'Secondary internal shift check if independent specimens unavailable. Swap BSE low with BSE high, SE low with SE high, then both. Test every ROI with its held-out model. Do not interpret as independent or as low dose.'])
    X={};P={};Y={}
    for k in sorted(regs):
        a=image(paths,k,'bse_low');b=image(paths,k,'se_low');y=label(paths,k)
        doc['source_data'][k]=dict(specimen=regs[k]['specimen'],bse_low=digest(a),se_low=digest(b),label=digest(y))
        x=base(a);X[k]=subset(x,'no_texture',False)
        P[k]=subset(combine([x,base(b)]),'no_texture',True);Y[k]=target(paths,k)
    with threadpool_limits(limits=1):
        for held in [None]+specs:
            tr=sorted(k for k in regs if regs[k]['specimen']!=held)
            name='external' if held is None else 'except_'+held
            x,p,y=train_arrays(tr,X,P,{k:Y[k] for k in tr},17)
            weights={}
            for prefix,arr in [('low_',x),('pair_',p)]:
                clf=fit_model(arr,y,1.)
                assert list(clf[-1].classes_)==[False,True]
                for key,value in [('mean',clf[0].mean_),('scale',clf[0].scale_),('coef',clf[1].coef_),('intercept',clf[1].intercept_)]:
                    weights[prefix+key]=value
                sample=base(image(paths,tr[0],'bse_low'))
                if prefix=='pair_':sample=combine([sample,base(image(paths,tr[0],'se_low'))])
                assert np.allclose(clf.predict_proba(subset(sample,'no_texture',prefix=='pair_'))[:,1],posterior(weights,sample,prefix=='pair_'),rtol=0,atol=1e-12)
            np.savez(HOME/(name+'.npz'),**weights)
            doc['models'][name]=dict(train_ids=tr,training_specimens=[s for s in specs if s!=held])
    doc['locked_at_utc']=datetime.now(timezone.utc).isoformat()
    doc['sha256']={p:sha(HOME/p) for p in ['locked.py','freeze.py','models.py','margin.py','method.py','selection.py','sem_io.py','estimates.py','versions.txt']+[k+'.npz' for k in doc['models']]}
    (HOME/'lock.json').write_text(json.dumps(doc,sort_keys=True,indent=2),encoding='utf-8')
    h=sha(HOME/'lock.json')
    (HOME/'lock.sha256').write_text(h)
    print(h,doc['locked_at_utc'])
if __name__=='__main__':freeze(Path(sys.argv[1]))
