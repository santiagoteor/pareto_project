"""Read-only regression of display portfolios against all 135 original cells."""
from pathlib import Path
import unittest,json,re,gzip,base64,hashlib,collections
ROOT=Path(__file__).resolve().parents[2];WEB=ROOT/'research-explorer/reporting'
def read(p):return json.loads(Path(p).read_text(encoding='utf-8-sig'))
def packed(p):return json.loads(gzip.decompress(base64.b64decode(re.search(r'atob\("([^"]+)"',p.read_text(encoding='utf-8')).group(1))))
def sid(v):return hashlib.sha256(json.dumps(v,sort_keys=True,separators=(',',':')).encode()).hexdigest()
def token(r):return (r['seed'],r['method'],r['p']['physical'],r['p']['id'],*r['p']['objectives'])
class SeedSetTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):cls.evidence=read(ROOT/'docs/scientific-final/evidence.json')
 def test_all_domains_have_full_identical_five_seed_identities(self):
  for case in sorted({c['case']for c in self.evidence['cells']}):
   with self.subTest(case=case):
    m=packed(WEB/'seed-identities'/(case+'.js'));self.assertEqual(m['domain_id'],sid(m['identity']))
    for seed in [101,202,303,404,505]:
     cell=next(c for c in self.evidence['cells']if c['case']==case and c['seed']==seed);p=ROOT/cell['source'];self.assertEqual(hashlib.sha256(p.read_bytes()).hexdigest(),cell['source_sha256']);self.assertEqual(read(p)['cache_domain'],m['runs'][str(seed)]['identity']);self.assertEqual(m['identity'],m['runs'][str(seed)]['identity'])
    for r in m['reference_domains'].values():self.assertEqual(m['identity'],r['identity']);self.assertEqual(m['domain_id'],r['domain_id'])
 def test_strict_fronts_and_every_alias_preserve_original_values(self):
  for case in sorted({c['case']for c in self.evidence['cells']}):
   m=packed(WEB/'seed-identities'/(case+'.js'));d=packed(WEB/'seed-fronts'/(case+'.js'));cs=[c for c in self.evidence['cells']if c['case']==case]
   for group in ['A','B','weighted_sum','epsilon_constraint','both']:
    with self.subTest(case=case,group=group):
     methods=['weighted_sum','epsilon_constraint']if group=='both'else[group]
     original=[dict(seed=c['seed'],method=method,p=p)for c in cs for method in methods for p in c['fronts'][method]]
     # Independent exact-coordinate frontier: minimum H per exact cost.
     bycost={}
     for r in original:
      c,h=r['p']['objectives'];bycost[c]=min(h,bycost.get(c,float('inf')))
     best=float('inf');vectors=set()
     for c,h in sorted(bycost.items()):
      if h<best:vectors.add((c,h));best=h
     self.assertEqual({tuple(r['p']['objectives'])for r in d['sets'][group]},vectors)
     expected=collections.Counter(token(r)for r in original if tuple(r['p']['objectives'])in vectors);actual=collections.Counter()
     for r in d['sets'][group]:
      rs=packed(WEB/'seed-details'/(r['detail_key']+'.js'))['records']if r.get('detail_key')else[r]
      self.assertEqual(len(rs),r['associated_count'])
      for q in rs:self.assertIn(q['seed'],[101,202,303,404,505]);self.assertEqual(q['domain_id'],m['domain_id']);actual[token(q)]+=1
     self.assertEqual(expected,actual)
     self.assertEqual(m['counts'][group]['own_physical'],len({r['p']['physical']for r in original}))
 def test_protected_scientific_files_and_player_unchanged(self):
  b=read(ROOT/'docs/explorer-combined-seeds-20261209/BEFORE.json')
  for name,expected in b['protected'].items():self.assertEqual(hashlib.sha256((ROOT/name).read_bytes()).hexdigest(),expected,name)
if __name__=='__main__':unittest.main()
