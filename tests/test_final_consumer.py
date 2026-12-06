import json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from experiments import official_routing

class FinalConsumerTests(unittest.TestCase):
 def test_final_schema_uses_validated_executor(self):
  cfg={'schema':'scientific-final-v1','optimization_seeds':[101],'case':'fixture'}
  with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{'PYTHONHASHSEED':'101'}),patch('sys.argv',['run.py','--config','fixture.json','--run-id','isolated','--seed','101']),patch.object(official_routing,'read',return_value=cfg),patch.object(official_routing,'load_prepared',return_value=('prepared',)),patch.object(official_routing,'PROJECT',Path(d)),patch.object(official_routing,'source_identity',return_value={'identity':'fixed'}),patch('src.arc_routing.campaign_execution.execute_cell',return_value={'complete':True}) as execute,patch.object(official_routing,'run_prepared',side_effect=AssertionError('Legacy budget dispatch')):
   official_routing.main();execute.assert_called_once_with(cfg,Path(d)/'outputs/arc/official/isolated/fixture/101',101,('prepared',),{'identity':'fixed'})
 def test_validate_only_does_not_optimize(self):
  cfg={'schema':'scientific-final-v1','optimization_seeds':[101],'case':'fixture'}
  with patch.dict(os.environ,{'PYTHONHASHSEED':'101'}),patch('sys.argv',['run.py','--config','fixture.json','--run-id','isolated','--seed','101','--validate-only']),patch.object(official_routing,'read',return_value=cfg),patch.object(official_routing,'load_prepared',return_value=('prepared',)),patch('src.arc_routing.campaign_execution.execute_cell',side_effect=AssertionError('Unexpected optimization')):
   official_routing.main()
if __name__=='__main__':unittest.main()
