"""Focused consolidation regressions; no routing or research campaign execution."""
import ast,copy,hashlib,json,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from bootstrap import activate,PROJECT,DATA
activate()
from experiments.configuration import resolve
from experiments.controller import plan,scientific_configuration
from instances import generate

class Consolidation(unittest.TestCase):
 def test_non_predefined_reproducible(self):
  cfg=resolve(size=9);settings=dict(cfg['demand'],source='generated')
  for b in cfg['neighborhoods']:
   first,_=generate(9,b,settings);second,_=generate(9,b,settings)
   self.assertEqual(first,second);self.assertEqual(len(first['clients']),9);self.assertEqual(sum(c['Demand'] for c in first['clients']),first['total_packages']);self.assertEqual(len({c['address_id'] for c in first['clients']}),9)
  with self.assertRaises(ValueError):resolve(size=0)
 def test_exact_policy_and_real_branch(self):
  tree=ast.parse((PROJECT/'src/science/statistical_campaign.py').read_text());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=='optimize');branch=next(n for n in fn.body if isinstance(n,ast.If) and '_exact_enabled' in ast.unparse(n.test))
  for n,no in [(11,False),(50,False),(8,True)]:
   cfg=resolve(size=n,no_exact=no);self.assertFalse(cfg['exact_enabled']);namespace=dict(cfg=dict(_exact_enabled=cfg['exact_enabled'],exact_threshold=cfg['algorithms']['exact_threshold']),size=n)
   # A false exact branch executes without any solver/domain names in scope.
   exec(compile(ast.Module(body=[branch],type_ignores=[]),'exact-policy','exec'),namespace)
  self.assertTrue(resolve(size=10)['exact_enabled'])
 def test_optional_nsga_selection_and_budgets(self):
  default=resolve(size=8);both=resolve(size=8,nsga2=True);self.assertEqual(default['scientific'],both['scientific']);self.assertFalse(default['algorithms']['nsga2']);self.assertTrue(both['algorithms']['br_ils'])
  def tasks(cfg):
   out=PROJECT/'outputs/N8/test-plan-only';c=scientific_configuration(cfg,out,{})
   return plan(c,cfg,out)
  self.assertFalse(any(i.startswith('nsga2-') for i,_,_ in tasks(default)))
  self.assertEqual(sum(i.startswith('nsga2-') for i,_,_ in tasks(both)),90)
 def test_scientific_cores_unchanged(self):
  sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
  for name in ['search.py','framework.py','historical_models.py','statistical_validation.py','statistical_objective.py']:
   if not (DATA/'biobjective'/name).exists():continue
   if name=='search.py':
    def funcs(p):return [ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text(encoding='utf-8-sig')).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))]
    self.assertEqual(funcs(PROJECT/'src/science'/name),funcs(DATA/'biobjective'/name))
   else:self.assertEqual(sha(PROJECT/'src/science'/name),sha(DATA/'biobjective'/name),name)

 def test_utf8_instance_round_trip(self):
  import tempfile
  from instances import save_instances
  cfg=resolve(size=9);cfg['demand']['source']='generated'
  with tempfile.TemporaryDirectory() as tmp:
   out=Path(tmp);first=save_instances(cfg,out);second=save_instances(cfg,out);self.assertEqual(first,second)
 def test_own_performance_journal_survives_resume(self):
  import tempfile,types
  from experiments.executor import run_pool
  from experiments.run import atomic
  with tempfile.TemporaryDirectory() as tmp:
   root=Path(tmp);state=root/'state';state.mkdir();config=root/'config.json';config.write_text('{}');prior=[dict(log='already-completed.log',seconds=1.5,peak_resident_bytes=42,tasks=2)]
   atomic(state/'checkpoint.json',dict(campaign='unit',batches=prior))
   a=types.SimpleNamespace(workers='auto',memory_mb=3072,headroom_mb=1536,batch_size=2,config=config,stage=None,size=None,neighborhood=None,mode=None,window=None,model=None)
   run_pool(dict(_identity='unit'),a,[],state,root,atomic,lambda p:True,lambda c:None)
   self.assertEqual(json.loads((state/'checkpoint.json').read_text())['batches'],prior)

if __name__=='__main__':unittest.main()
