import ast
import json
from pathlib import Path
import numpy as np
import pandas as pd

root=Path(__file__).resolve().parent / 'Machine_Learning_for_Asset_Managers'
def defs(ch,names):
    nb=json.loads((root/f'Chapter_{ch}'/'Examples.ipynb').read_text(encoding='utf-8'))
    ns={'np':np,'pd':pd}
    found=[]
    for cell in nb['cells']:
        if cell['cell_type']!='code':
            continue
        for node in ast.parse(''.join(cell['source'])).body:
            if isinstance(node,ast.FunctionDef) and node.name in names:
                exec(compile(ast.Module(body=[node],type_ignores=[]),'<notebook function>','exec'),ns)
                found.append(node.name)
    assert set(found)==set(names),(ch,found)
    return ns
passed=[]
def report(name):
    passed.append(name)
    print('[PASS]', name, flush=True)
f=defs('02',{'mp_pdf','get_pca','random_covariance','cov_to_corr','denoise_correlation','targeted_shrinkage','detone_correlation','corr_to_cov','optimize_portfolio'})
density=f['mp_pdf'](1.0,8,points=2000)
area=np.trapezoid(density,density.index)
assert abs(area-1)<0.002 and (density>=0).all()
report('Marchenko-Pastur density area and nonnegativity')
rng=np.random.default_rng(7)
cov=f['random_covariance'](10,3,rng)
corr=f['cov_to_corr'](cov)
vals,vecs=f['get_pca'](corr)
np.testing.assert_allclose((vecs*vals)@vecs.T,corr,atol=1e-10)
np.testing.assert_allclose(np.diag(corr),1)
np.testing.assert_allclose(f['corr_to_cov'](corr,np.sqrt(np.diag(cov))),cov,atol=1e-10)
report('Spectral decomposition and covariance/correlation round trip')
for clean in [f['denoise_correlation'](vals,vecs,3),f['targeted_shrinkage'](vals,vecs,3),f['detone_correlation'](corr)]:
    np.testing.assert_allclose(clean,clean.T,atol=1e-10)
    np.testing.assert_allclose(np.diag(clean),1,atol=1e-10)
    assert np.linalg.eigvalsh(clean).min()>-1e-9
report('Denoising, targeted shrinkage and common-component removal')
w=f['optimize_portfolio'](np.diag([1.,2.,4.])).ravel()
np.testing.assert_allclose(w,[4/7,2/7,1/7])
report('Minimum-variance allocation on diagonal covariance')

g=defs('03',{'number_of_bins'})
assert g['number_of_bins'](500)>1
assert g['number_of_bins'](500,np.nan)==g['number_of_bins'](500)
try:
    g['number_of_bins'](1)
except ValueError:
    pass
else:
    raise AssertionError('Invalid sample size accepted')
report('Histogram bin-count and invalid-size guard')

h=defs('07',{'optimal_weights','intra_cluster_weights'})
c=np.diag([1.,2.,3.,4.])
w=h['optimal_weights'](c)
np.testing.assert_allclose(w, (1/np.diag(c))/(1/np.diag(c)).sum())
within,reduced=h['intra_cluster_weights'](c,{0:[0,1],1:[2,3]})
np.testing.assert_allclose(within.sum(axis=0),1)
np.testing.assert_allclose(reduced,within.T@c@within)
report('Nested allocation: normalized weights and covariance aggregation')

j=defs('08',{'max_sharpe_distribution'})
data=j['max_sharpe_distribution'](40000,[2],mean=2,std=3,seed=1)
assert len(data)==40000
assert abs(data.maximum.mean()-(2+3/np.sqrt(np.pi)))<.05
assert data.maximum.std()>1
report('Independent normal maximum: theoretical two-draw expectation')

print(f'NUMERICAL_CORE_CHECKS={len(passed)}')
