"""Small JSON resolver: defaults + optional GLIMS-style user configuration."""
import copy,json
from bootstrap import PROJECT,CODE

def merge(a,b):
 a=copy.deepcopy(a)
 for k,v in b.items():a[k]=merge(a[k],v) if isinstance(v,dict) and isinstance(a.get(k),dict) else copy.deepcopy(v)
 return a

def resolve(path=None,size=None,nsga2=False,no_exact=False):
 cfg=json.loads((CODE/'configs/default.json').read_text(encoding='utf-8-sig'))
 if path:cfg=merge(cfg,json.loads(path.read_text(encoding='utf-8-sig')))
 if size is not None:cfg['size']=size
 n=cfg['size']
 if isinstance(n,bool) or not isinstance(n,int) or n<1:raise ValueError('size must be an arbitrary positive integer')
 for key,allowed in [('neighborhoods',['B10','B04','B08']),('modes',['driving','cycling','walking']),('historical_periods',['2024-2025','2023-2025']),('models',['observed','poisson','negative_binomial','gamma_poisson','kde','nkde'])]:
  if not cfg[key] or len(set(cfg[key]))!=len(cfg[key]) or any(v not in allowed for v in cfg[key]):raise ValueError('Invalid or duplicate '+key)
 if nsga2:cfg['algorithms']['nsga2']=True
 if no_exact:cfg['algorithms']['exact']=False
 threshold=cfg['algorithms']['exact_threshold']
 if isinstance(threshold,bool) or not isinstance(threshold,int) or threshold<0:raise ValueError('exact_threshold must be a nonnegative integer')
 cfg['exact_enabled']=bool(cfg['algorithms']['exact'] and n<=threshold)
 if not cfg['algorithms']['br_ils'] and not cfg['algorithms']['nsga2']:raise ValueError('Select at least one optimizer')
 for r in cfg['scientific']['exploration']['rounds']:
  if str(n) not in r['proposals']:r['proposals'][str(n)]=r['proposals']['8' if n<=8 else ('20' if n<=20 else '50')]
 seeds=cfg['seeds'];rounds=cfg['scientific']['exploration']['rounds'];count=sum(len(r['seeds']) for r in rounds)
 if len(seeds)!=count or len(set(seeds))!=count:raise ValueError('seeds must supply distinct seeds for all registered round slots')
 offset=0
 for r in rounds:slots=len(r['seeds']);r['seeds']=seeds[offset:offset+slots];offset+=slots
 return cfg
