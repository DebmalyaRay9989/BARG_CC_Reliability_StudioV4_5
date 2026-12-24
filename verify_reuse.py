from pathlib import Path
from time import perf_counter
from statistics import median
import hashlib,json
import numpy as np
import pandas as pd
import engine
from validation import original_engine as v32
from document_pipeline import _extract_zip
from reuse import FitCache

records,_=_extract_zip(Path('data/demo_mixed_documents.zip'),ocr=False)
data=engine.prepare_documents(records,17)
print('Demo record count',len(records))
for profile in ('Quick','Research'):
    for gate in (0.,.75):
        cache=FitCache()
        for end in (3,5,4):
            args=(records,2,end,17,gate)
            old=v32.cluster_documents(*args,prepared=data,profile=profile)
            new=engine.cluster_documents(*args,prepared=data,profile=profile,fit_cache=cache)
            assert old['best_k']==new['best_k']
            for k in ('embedding','labels'): np.testing.assert_array_equal(old[k],new[k])
            for k in ('details','diagnostics'): pd.testing.assert_frame_equal(old[k],new[k],check_exact=True)
            def audit(mod,r):
                return mod.view_loss_audit(r['views'],r['mask'],r['scores'],gate,r['best_k'],17,.35,r['labels'])
            pd.testing.assert_frame_equal(audit(v32,old),audit(engine,new),check_exact=True)
            if end==4: assert new['fit_count']==0
            print('PASS',profile,gate,end,new['fit_count'],'new',new['reused_fits'],'reused')
cache=FitCache()
def solve(x,seed=4,n=3):return cache.bind(x,engine.fit_lloyd)(2,seed,n)
x=np.random.default_rng(1).normal(size=(100,6))
a=solve(x); a[0][:]=9
assert 9 not in solve(x)[0]
solve(x,5);solve(x,4,10);solve(x[::-1]);assert cache.hits==1
for i in range(30):solve(x+i)
assert len(cache.items)==24 and cache.bytes<=cache.budget
print('PASS invalidation, copy isolation and eviction')
timings=[[],[]]
for i in range(5):
    cache=FitCache()
    engine.cluster_documents(records,2,3,17,0,prepared=data,fit_cache=cache)
    for j in (i%2,1-i%2):
        start=perf_counter()
        r=(engine if j else v32).cluster_documents(records,2,5,17,0,prepared=data,**({'fit_cache':cache} if j else {}))
        timings[j].append(perf_counter()-start)
        assert r['fit_count']==(2 if j else 4)
print('Research K2–5 after K2–3, prepared features, 5 repeats, seconds (V3.2 then V4)',timings)
print('Median seconds:',list(map(median,timings)))
