import copy,unittest
from src.arc_routing.rate_interface import RateBundle
from src.arc_routing.rate_integration import acquisition_weights,evaluate_components,build_dp,reevaluate_portfolio
from src.reporting.historical_interpretation import interpretation,representatives
from tests.test_arc_routing import fixture

def bundle():
    return RateBundle.parse(dict(schema='vehicles-rates-1',group='cycling',years=[2024,2025],source='synthetic integration only',units='assigned-events/km/year',intersection_units='assigned-events/year',status='synthetic_test',corridors={'C':dict(mean=2.,kind='observed',provenance='fixture'),'zero':dict(mean=0.,kind='observed',provenance='fixture'),'missing':dict(mean=None,kind='unknown',provenance='fixture')},intersections={'J':dict(mean=3.,kind='estimated',provenance='fixture')}),mode='cycling',years=[2024,2025],allow_test_fixture=True)

class IntegrationTests(unittest.TestCase):
    def test_acquisition_preserves_unknown_zero_and_ambiguity(self):
        edge=dict(coordinate_key='a',fractions={'C':.4,'zero':.2,'missing':.1},physical_sources=['way1'],literal_levels=[{'layer':None}])
        transfer=dict(ambiguous_coordinate_keys=[],edges={'a':edge})
        original=copy.deepcopy(transfer);r=acquisition_weights(bundle(),transfer)
        self.assertAlmostEqual(r['values']['a'][0],.4);self.assertAlmostEqual(r['values']['a'][1],.4)
        self.assertEqual(original,transfer)
        transfer['ambiguous_coordinate_keys']=['a'];self.assertEqual(acquisition_weights(bundle(),transfer)['values'],{})
    def test_synthetic_osrm_dataset_rejected_before_external_io(self):
        from unittest.mock import patch
        from src.arc_routing.osrm import dataset
        with patch('src.arc_routing.osrm.docker',side_effect=AssertionError('No Docker in a synthetic admission test')):
            with self.assertRaises(ValueError):dataset('cycling','test',.5,{}, {},{},None,rate_bundle=bundle())
            with self.assertRaises(ValueError):dataset('driving','test',.5,{}, {},{},None,rate_bundle=bundle(),allow_synthetic=True)
    def test_future_predictor_explicit_and_provenanced(self):
        t=dict(ambiguous_coordinate_keys=[],edges={'a':dict(coordinate_key='a',fractions={},physical_sources=['w'])})
        r=acquisition_weights(bundle(),t,predictor=lambda row:dict(mean=4,units='assigned-events/km/year',kind='predicted',provenance='synthetic callback'))
        self.assertEqual(r['values']['a'],(2.,0.))
        with self.assertRaises(ValueError):acquisition_weights(bundle(),t,predictor=lambda row:dict(mean=4))
    def test_repeated_traversal_and_unassociated_geometry(self):
        p=dict(distance_m=1000,unit_lengths_m={'C':400,'zero':200})
        r=evaluate_components(bundle(),[p,p]);self.assertEqual(r['linear_partial'],1.6)
        self.assertEqual((r['supported_m'],r['unsupported_m']),(1200,800));self.assertIsNone(r['combined_objective'])
    def test_nodal_uses_tour_composer_not_path_counts(self):
        class Index:
            calls=[]
            def evaluate(self,keys):
                self.calls.append(keys)
                return [dict(unit='J',accepted=True,origin_inside=False),dict(unit='X',accepted=True,origin_inside=False),dict(unit='Y',accepted=False,origin_inside=False)]
        i=Index();b=bundle();b.payload['intersections']['X']=dict(mean=0.,kind='observed',provenance='fixture zero')
        r=evaluate_components(b,[],visit_index=i,tours=[['a','b']])
        self.assertEqual(i.calls,[['a','b']]);self.assertEqual(r['nodal_partial'],3)
        self.assertEqual(r['visits_without_coefficient'],{});self.assertEqual(r['pending_visits'],{'Y':1})
    def test_dp_consumes_bundle_without_changing_cost_or_paths(self):
        cat,inst,rule=fixture();snapshot=copy.deepcopy(cat);engine=build_dp(bundle(),cat,inst,rule)
        self.assertTrue(engine.plan_front([[1,2],[3,4]]));self.assertEqual(cat,snapshot)
        b=bundle();b.payload['corridors'].pop('C')
        with self.assertRaises(ValueError):build_dp(b,cat,inst,rule)
    def test_same_portfolio_retains_identity_and_cost(self):
        cat={'paths':{'p':dict(distance_m=100,unit_lengths_m={'C':100})}}
        sol=[dict(id='same',cost_eur=42,tours=[dict(path_ids=['p','p'])])]
        r=reevaluate_portfolio(bundle(),cat,sol)[0]
        self.assertEqual((r['solution_id'],r['cost_eur'],r['components']['linear_partial']),('same',42,.4))
    def test_kde_is_not_silently_treated_as_corridor_rate(self):
        b=bundle();b.payload['units']='assigned-events/km2/year'
        with self.assertRaises(ValueError):evaluate_components(b,[])
    def test_existing_estimated_count_unit_label_is_compatible(self):
        b=bundle();b.payload['units']='estimated-assigned-events/km/year'
        self.assertEqual(evaluate_components(b,[dict(distance_m=1000,unit_lengths_m={'C':1000})])['linear_partial'],2)
    def test_existing_kde_coefficients_report_their_own_dimensions(self):
        b=bundle();b.payload['units']='estimated-assigned-events/km^2/year'
        r=evaluate_components(b,[dict(distance_m=1000,unit_lengths_m={'C':1000})])
        self.assertEqual(r['linear_units'],'estimated-assigned-events/km/year')
        from src.arc_routing.rate_integration import require_dimensions
        with self.assertRaises(ValueError):require_dimensions(b)
    def test_reporting_zero_missing_compatibility(self):
        row=dict(scenario='B10',mode='cycling',years=[2024,2025],representation='observed',units='assigned-events/year',support_version='v1',cost_eur=12,historical_partial=1,distance_m=2000)
        ref=dict(row,cost_eur=10,historical_partial=2);r=interpretation(row,ref)
        self.assertEqual((r['cost_premium_pct'],r['historical_reduction_pct'],r['historical_relative_100'],r['historical_per_travel_km']),(20,50,50,.5))
        r=interpretation(row,dict(ref,historical_partial=0));self.assertIsNone(r['historical_relative_100'])
        with self.assertRaises(ValueError):interpretation(row,dict(ref,mode='walking'))
    def test_representative_ties_do_not_invent_points(self):
        rows=[dict(id='a',cost_eur=1,historical_partial=4),dict(id='b',cost_eur=2,historical_partial=2),dict(id='c',cost_eur=4,historical_partial=1)]
        self.assertEqual([r['id'] for r in representatives(rows)],['a','b','c'])
        self.assertEqual(len(representatives([rows[0],dict(rows[0],id='z')])),1)

if __name__=='__main__':unittest.main()
