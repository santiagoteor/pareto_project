import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from tests.test_rate_integration import bundle
from src.arc_routing.rate_integration import evaluate_components,reevaluate_portfolio,acquisition_weights

class StrictRatesTests(unittest.TestCase):
    def test_missing_and_null_corridor_raise_in_direct_and_portfolio_evaluation(self):
        for unit in ['absent','missing']:
            path=dict(distance_m=100,unit_lengths_m={unit:100})
            with self.subTest(unit=unit):
                with self.assertRaisesRegex(ValueError,unit):evaluate_components(bundle(),[path])
                with self.assertRaisesRegex(ValueError,'solution bad'):
                    reevaluate_portfolio(bundle(),{'paths':{'p':path}},[dict(id='bad',cost_eur=2,tours=[dict(path_ids=['p'])])])
    def test_zero_is_valid_and_unused_unknown_does_not_block_known_units(self):
        r=evaluate_components(bundle(),[dict(distance_m=100,unit_lengths_m={'zero':100})])
        self.assertEqual((r['linear_partial'],r['supported_m'],r['unsupported_m']),(0,100,0))
    def test_missing_or_null_accepted_nodal_rate_raises(self):
        class Index:
            def evaluate(self,keys):return [dict(unit='J',accepted=True,origin_inside=False)]
        for missing in [True,False]:
            b=bundle()
            if missing:b.payload['intersections'].pop('J')
            else:b.payload['intersections']['J'].update(mean=None,kind='unknown')
            with self.assertRaisesRegex(ValueError,'intersection coefficient for J'):
                evaluate_components(b,[],visit_index=Index(),tours=[['p']])
    def test_cli_fails_before_creating_front_or_outputs(self):
        from experiments.reevaluate_rate_bundle import main
        for unit in ['absent','missing']:
            with tempfile.TemporaryDirectory() as directory:
                root=Path(directory);out=root/'out'
                values={'bundle':bundle().payload,'catalogue':{'paths':{'p':dict(distance_m=100,unit_lengths_m={unit:100})}},'portfolio':[dict(id='bad',cost_eur=2,tours=[dict(path_ids=['p'])])]}
                for name,value in values.items():(root/(name+'.json')).write_text(json.dumps(value),encoding='utf-8')
                argv=['test','--bundle',str(root/'bundle.json'),'--catalogue',str(root/'catalogue.json'),'--portfolio',str(root/'portfolio.json'),'--out',str(out),'--mode','cycling','--years','2024','2025','--scenario','synthetic','--support-version','test','--synthetic-test']
                with patch('sys.argv',argv),self.assertRaisesRegex(ValueError,unit):main()
                self.assertFalse(out.exists(),'Invalid partial objective must not produce a new Pareto artifact')
    def test_acquisition_guard_retains_unknown_fraction(self):
        transfer=dict(ambiguous_coordinate_keys=[],edges={'a':dict(coordinate_key='a',fractions={'missing':.5,'absent':.5},physical_sources=['way'])})
        r=acquisition_weights(bundle(),transfer)
        self.assertEqual(r['values']['a'][1],1.)
        self.assertEqual(r['provenance']['a']['known_fraction'],0)

if __name__=='__main__':unittest.main()
