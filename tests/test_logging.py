import sys,tempfile,unittest,json,hashlib
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bootstrap import activate
activate()
import portable_runtime
sys.path.insert(0,str(portable_runtime.GLIMS))
from search import run
from evaluation_logging import EvaluationLog
class Logging(unittest.TestCase):
 def test_transparent_and_compact(self):
  class D:
   clients=[1,2];source_plans=[(0,1)]
   tours=[SimpleNamespace(mask=1,cost=5.,history=4.,reference=SimpleNamespace(order=(1,))),SimpleNamespace(mask=2,cost=6.,history=5.,reference=SimpleNamespace(order=(2,))),SimpleNamespace(mask=3,cost=8.,history=10.,reference=SimpleNamespace(order=(1,2)))]
   evaluation_stats={}
   def evaluate(self,plan):return dict(cost=dict(total_eur=sum(self.tours[i].cost for i in plan)),linear_observed_index=sum(self.tours[i].history for i in plan),historical=dict(physical_identity=hashlib.sha256(repr(tuple(sorted(plan))).encode()).hexdigest()),lengths={},nodal={})
  first=run(D(),'weighted',.5,42,50,maximum_screenings=20000)
  with tempfile.TemporaryDirectory() as tmp:
   d=D();original=d.evaluate;log=EvaluationLog(tmp,[100,100],dict(evaluation_interval=5,seconds_interval=5),lambda rows,ref:0.)
   log.begin('job',dict(method='weighted',seed=42,parameter=.5))
   def observe(plan):r=original(plan);log.record(plan,r);return r
   d.evaluate=observe;second=run(d,'weighted',.5,42,50,maximum_screenings=20000);log.end('job',second);log.close()
   for key in ['winner','archive','proposals','distinct_evaluated','score_screenings']:self.assertEqual(first[key],second[key])
   saved=json.loads((Path(tmp)/'evaluation_log.json').read_text());self.assertGreater(saved['repeated_evaluations'],0);self.assertEqual(saved['distinct_solutions'],2);self.assertTrue((Path(tmp)/'convergence.jsonl').exists())
if __name__=='__main__':unittest.main()
