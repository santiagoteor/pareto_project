"""Synthetic end-to-end smoke and resume; no OSRM or production campaign."""
import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from tests.test_combined_history import fixture
from tests.test_intersection_visits import evaluator,OUT
from tests.test_rate_integration import bundle
from src.arc_routing.intersection_visits import PathVisitIndex
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.combined_pipeline import CombinedGuideOracle,merge_rate_bundles,compile_catalogue
from experiments.combined_rates_pilot import compute,preflight,vector_recovery_count
from bootstrap import CODE

class CombinedPilotTests(unittest.TestCase):
    def test_node_bundle_merge_dimensions_and_provenance(self):
        c=bundle().payload;n=dict(c,units='assigned-events/year',intersection_units='assigned-events/year')
        c=dict(c);c.pop('intersections');m=merge_rate_bundles(c,n,mode='cycling',years=[2024,2025],allow_test_fixture=True)
        self.assertIn('J',m.payload['intersections']);self.assertIn('corridors',m.payload['component_sources'])
        bad=dict(n,years=[2023,2024,2025])
        with self.assertRaises(ValueError):merge_rate_bundles(c,bad,mode='cycling',years=[2024,2025],allow_test_fixture=True)
    def test_pending_od_boundaries_are_not_prematurely_rejected(self):
        from types import SimpleNamespace
        from tests.test_intersection_visits import ENTRY,EXIT
        ev=evaluator();ledger=[OUT,ENTRY,EXIT,OUT]
        classify=lambda p:dict(kind='unknown',unit=None,rule='pending_intersection_or_boundary') if p['evidence'] else dict(kind='corridor',unit='C')
        cat=dict(paths={'p':dict(distance_m=8.,unit_lengths_m={'C':4.},ledger=ledger)},pairs=[dict(u=0,v=1,paths=['p'])])
        usable,ix,part,report=compile_catalogue(cat,SimpleNamespace(ev=ev,classify=classify),bundle())
        self.assertIn('p',usable['paths']);self.assertEqual(report['rejected_paths'],[])
        self.assertEqual(len(report['provisional_intersection_pieces']),2)
        r=bundle().combined_objective(usable,[['p']],visit_index=ix,partition=part)
        self.assertTrue(r['historical_objective_complete']);self.assertAlmostEqual(r['combined_objective'],3.008)
    def test_physical_rate_copies_need_explicit_identity_and_not_summing(self):
        c=bundle().payload;n=dict(c,units='assigned-events/year',intersection_units='assigned-events/year',representation='eb_nb2_physical_intersection')
        n['intersections']={'J1':dict(mean=3.,kind='estimated',provenance='fixture physical P'),'J2':dict(mean=3.,kind='estimated',provenance='fixture physical P')}
        with self.assertRaises(ValueError):merge_rate_bundles(c,n,mode='cycling',years=[2024,2025],allow_test_fixture=True)
        b=merge_rate_bundles(c,n,mode='cycling',years=[2024,2025],allow_test_fixture=True,intersection_groups={'J1':'P','J2':'P'})
        self.assertEqual(b.intersection_rates(),{'P':3.});self.assertEqual(len(b.payload['intersection_source_records']),2)
        n['intersections']['J2']['mean']=4.
        with self.assertRaises(ValueError):merge_rate_bundles(c,n,mode='cycling',years=[2024,2025],allow_test_fixture=True,intersection_groups={'J1':'P','J2':'P'})
    def test_continuous_two_j_members_charge_one_physical_visit(self):
        from types import SimpleNamespace
        from tests.test_intersection_visits import ENTRY,EXIT,piece
        ev=evaluator();ev.coords.update({2:(1.,0.),3:(3.,0.)})
        ev.units={'J1':dict(id='J1',type='intersection',nodes=[1],signature=[None]*4),'J2':dict(id='J2',type='intersection',nodes=[2],signature=[None]*4)}
        def evidence(p,ids):return dict(p,evidence=[dict(unit=u,status='context_accepted') for u in ids])
        ledger=[OUT,evidence(ENTRY,['J1']),evidence(piece(1,2,end=1,distance=1),['J1','J2']),evidence(piece(2,3),['J2']),OUT]
        context=SimpleNamespace(ev=ev,classify=lambda p:dict(kind='unknown',rule='pending_intersection_or_boundary') if len(p['evidence'])>1 else dict(kind='intersection',unit=p['evidence'][0]['unit']) if p['evidence'] else dict(kind='corridor',unit='C'))
        c=bundle().payload;n=dict(c,units='assigned-events/year',intersection_units='assigned-events/year',representation='eb_nb2_physical_intersection',intersections={'J1':dict(mean=3.,kind='estimated',provenance='fixture'),'J2':dict(mean=3.,kind='estimated',provenance='fixture')})
        b=merge_rate_bundles(c,n,mode='cycling',years=[2024,2025],allow_test_fixture=True,intersection_groups={'J1':'P','J2':'P'})
        cat=dict(paths={'p':dict(distance_m=9.,unit_lengths_m={'C':4.},ledger=ledger)},pairs=[dict(u=0,v=1,paths=['p'])])
        usable,ix,part,report=compile_catalogue(cat,context,b)
        r=b.combined_objective(usable,[['p']],visit_index=ix,partition=part)
        self.assertEqual(r['accepted_visits'],{'P':1});self.assertEqual(r['nodal_partial'],3.)
        self.assertTrue(r['historical_objective_complete']);self.assertAlmostEqual(r['combined_objective'],3.008)
    def test_delivered_imputed_rate_is_not_vetoed_by_legacy_denominator(self):
        from types import SimpleNamespace
        from src.arc_routing.spatial import evaluate_path
        context=SimpleNamespace(units={'C':dict(denominator_valid=False)},ev=SimpleNamespace(geometry_ledger=lambda *a:[dict(osrm_m=10.,evidence=[])]),classify=lambda p:dict(kind='corridor',unit='C'))
        body=dict(routes=[dict(distance=10.,legs=[dict(annotation=dict(distance=[10.]))])])
        legacy=evaluate_path(context,body,'cycling',{'delivered':{'C':2.}})
        current=evaluate_path(context,body,'cycling',{'delivered':{'C':2.}},delivered_support=True)
        self.assertEqual(legacy['unit_lengths_m'],{});self.assertEqual(current['unit_lengths_m'],{'C':10.})
        missing=evaluate_path(context,body,'cycling',{'delivered':{}},delivered_support=True)
        self.assertEqual(missing['unit_lengths_m'],{});self.assertEqual(missing['invalid_denominator_m'],10.)
    def test_native_baseline_uses_full_tour_objective(self):
        cat,inst,rule,ix,part=fixture(2);engine=CombinedFixedPlanDP(bundle(),cat,inst,rule,visit_index=ix,exclude_origin=False,partition=part)
        o=CombinedGuideOracle(cat,inst,rule,{'C':2},.5,engine=engine);row=o.evaluate([[1,2]])
        self.assertTrue(row['feasible']);self.assertAlmostEqual(row['objectives'][1],sum(t['historical_linear']+t['historical_nodal'] for t in row['tours']))
    def test_actual_synthetic_smoke_resume_preserves_completed_job(self):
        cat,inst,rule,old,part=fixture(2);ix=PathVisitIndex(evaluator(),visit_policy='circulation')
        for pid in cat['paths']:ix.add(pid,[OUT])
        cfg=json.loads((CODE/'configs/combined-rates-pilot.json').read_text(encoding='utf-8'))
        with tempfile.TemporaryDirectory() as d:
            prepared=(Path(d),cat,inst,rule,None,ix,part)
            with patch('experiments.combined_rates_pilot.certify',return_value={'synthetic':True}):
                first=compute(cfg,prepared,bundle(),smoke=True)
                file=next((Path(d)/'jobs').glob('*.json'));raw=file.read_bytes();mtime=file.stat().st_mtime_ns
                with patch('experiments.combined_rates_pilot.solve_native',side_effect=AssertionError('Completed job repeated')):
                    second=compute(cfg,prepared,bundle(),smoke=True)
                self.assertEqual(raw,file.read_bytes());self.assertEqual(mtime,file.stat().st_mtime_ns);self.assertEqual(first,second)
                record=json.loads(raw);self.assertEqual(record['optimization_seed'],101);self.assertEqual(record['iterations'],100);self.assertEqual(record['patience'],20)
                full=compute(cfg,prepared,bundle(),smoke=False);self.assertTrue(full['complete'])
                self.assertEqual(raw,file.read_bytes());self.assertTrue((Path(d)/'method-fronts/dp-epsilon_constraint.json').exists())
    def test_recovery_counts_vectors_not_rows(self):
        exact=[dict(objectives=[1.,2.]),dict(objectives=[1.,2.]),dict(objectives=[2.,1.])]
        self.assertEqual(vector_recovery_count(exact,[dict(objectives=[1.,2.])]),1)
    def test_prepare_provenance_and_instance_names_do_not_collide_on_windows(self):
        from experiments.combined_rates_pilot import prepare
        import hashlib
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/'frozen.json';raw=b'{"clients": [], "frozen": true}';source.write_bytes(raw)
            case=root/'N8/B10/cycling';case.mkdir(parents=True);(case/'catalogue-raw.json').write_text('{}')
            with patch('experiments.combined_rates_pilot.frozen_instance',return_value=(json.loads(raw),source)), patch('experiments.combined_rates_pilot.load_context',return_value=object()), patch('experiments.combined_rates_pilot.load_rules',return_value=({},None,{'cycling':object()},None)), patch('experiments.combined_rates_pilot.compile_catalogue',return_value=({'paths':{},'pairs':[]},None,{}, {'missing_od_pairs':[]})):
                prepare({},root,8,'B10','cycling',None)
            manifest=case/'INSTANCE_PROVENANCE.json';instance=case/'instance.json'
            self.assertNotEqual(manifest.name.casefold(),instance.name.casefold())
            self.assertEqual(instance.read_bytes(),raw);self.assertEqual(source.read_bytes(),raw)
            self.assertEqual(json.loads(manifest.read_text())['sha256'],hashlib.sha256(raw).hexdigest())

    def test_prepare_binds_actual_transfer_identity_before_acquisition(self):
        from experiments.combined_rates_pilot import prepare
        from types import SimpleNamespace
        context=SimpleNamespace();cat={'paths':{},'pairs':[]}
        def acquire(*args,**kwargs):
            self.assertEqual(args[3]._arc_transfer_identity,'actual-delivered-transfer')
            return cat
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);source=root/'frozen.json';source.write_text('{"clients": []}')
            cfg={'acquisition_preferences':[{'name':'economic_priority','alpha':0,'guard':600}],'profiles':{'cycling':'unused'}}
            with patch('experiments.combined_rates_pilot.frozen_instance',return_value=({'clients':[]},source)), patch('experiments.combined_rates_pilot.load_context',return_value=context), patch('experiments.combined_rates_pilot.load_rules',return_value=({},None,{'cycling':object()},None)), patch('experiments.combined_rates_pilot.transfer',return_value=({'identity':'actual-delivered-transfer'},{})), patch('experiments.combined_rates_pilot.dataset',return_value=('unused',{})), patch('experiments.combined_rates_pilot.acquire',side_effect=acquire), patch('experiments.combined_rates_pilot.compile_catalogue',return_value=(cat,None,{}, {'missing_od_pairs':[]})):
                prepare(cfg,root,8,'B10','cycling',bundle())

    def test_preflight_has_no_external_io_or_rate_fallback(self):
        cfg=json.loads((CODE/'configs/combined-rates-pilot.json').read_text(encoding='utf-8'))
        cfg.pop('intersection_groups',None)
        cfg['rates']={'cycling':{'corridors':'no-such-delivery/c.json','intersections':'no-such-delivery/n.json'}}
        with patch('src.arc_routing.osrm.docker',side_effect=AssertionError('Preflight called Docker')):
            result,bundles=preflight(cfg)
        self.assertFalse(result['ready']);self.assertEqual(len(result['missing']),2);self.assertEqual(bundles,{})

if __name__=='__main__':unittest.main()
