"""Synthetic integrity checks of the real completed-stage migration routine."""
import copy,json,tempfile,unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from bootstrap import activate
activate()
import experiments.scientific_reboot_recovery as recovery
from src.arc_routing.certified_store import CertifiedStore
from src.arc_routing.common import key,save,read,sha
from tests.test_certified_store import row
class MigrationTests(unittest.TestCase):
 def exercise(self,mode):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);source=root/'source';dest=root/'destination';source.mkdir()
   old={k:'frozen' for k in ('files','index','rules','endpoint_rule','mode','years','economic_source','glims_dependency')};old['sources']='old-runtime'
   new=dict(old,sources='new-IO-runtime')
   if mode=='domain':new['files']='changed'
   oldcache=root/'cache/arc/scientific-final/certificates'/(key(old)+'.sqlite');payload=row()
   def validator(rows):
    self.assertTrue(all(v['objectives']==payload['objectives'] for v in rows));return {'validated_solutions':len(rows)}
   with CertifiedStore(oldcache,old) as store:ref=store.certify([payload],validator)[0]
   before=sha(oldcache);save(source/'IDENTITY.json',{'domain':old,'seed':101,'preliminary':False});save(source/'initialization.json',{'solutions':[ref],'consulted_plans':[[[1]]],'charged_initialization_plans':1});save(source/'jobs/A-cost.json',{'complete':True,'solutions':[ref],'seed':101})
   fake=SimpleNamespace(domain=new,cache=root/'new-cache.sqlite',validator=validator)
   with patch.object(recovery,'PROJECT',root),patch('experiments.official_routing.load_prepared',return_value=None),patch('experiments.official_routing.source_identity',return_value={}),patch('src.arc_routing.campaign_execution.Execution',return_value=fake):
    if mode=='ok':
     result=recovery.migrate_stages(source,dest,{},101,False);self.assertEqual(result['completed_stages_not_searched_again'],['A-cost']);out=read(dest/'initialization.json');self.assertEqual(out['solutions'][0]['objectives'],ref['objectives']);self.assertEqual(out['charged_initialization_plans'],1);self.assertEqual(out['consulted_plans'],[[[1]]])
    else:
     with self.assertRaises(ValueError):recovery.migrate_stages(source,dest,{},202 if mode=='seed' else 101,False)
     self.assertFalse(dest.exists())
   self.assertEqual(sha(oldcache),before)
 def test_valid_stage_is_recertified_without_source_write_or_search(self):self.exercise('ok')
 def test_different_seed_is_not_imported(self):self.exercise('seed')
 def test_changed_physical_domain_is_rejected(self):self.exercise('domain')
