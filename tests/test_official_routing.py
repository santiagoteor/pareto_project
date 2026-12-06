import copy,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from tests.test_combined_history import fixture
from tests.test_rate_integration import bundle
from src.arc_routing.dp_search import DPOracle
from src.arc_routing.combined_history import CombinedFixedPlanDP
from src.arc_routing.certified_search import solve_certified
from src.arc_routing.initialization import common_initialization
from src.arc_routing.pareto_archive import ParetoArchive
from src.arc_routing.certified_store import CertifiedStore
from src.arc_routing.result_stream import write_array
from experiments.official_routing import run_prepared,annotate


def setup():
    cat,inst,rule,index,part=fixture(4)
    for pid,p in cat['paths'].items():
        pair=next(r for r in cat['pairs'] if pid in r['paths']);p['origin']=pair['u'];p['destination']=pair['v']
    return cat,inst,rule,None,index,part,bundle()


def validation(rows,*args,**kwargs):
    return {'validated_solutions':len(rows),'cost_error':0.,'historical_error':0.,'synthetic':True}


class OfficialTests(unittest.TestCase):
    def test_pool_matches_validated_manual_procedure(self):
        cat,inst,rule,_,ix,part,b=setup()
        def factory():
            e=CombinedFixedPlanDP(b,cat,inst,rule,visit_index=ix,exclude_origin=False,partition=part,require_complete_visits=True)
            def oracle(a):
                e.begin_job(float('inf'));return DPOracle(cat,inst,rule,{'C':2},a,None,10.,10.,engine=e)
            return oracle
        old=factory();archive=ParetoArchive()
        for a in (0.,.5,1.):
            o=old(a);solve_certified(o,101,5,3,12,'BR-G0');archive.extend(annotate(r) for r in o.discovery_front)
        rows,meta=common_initialization(factory(),101,5,3,12,annotate)
        self.assertEqual(rows,archive.values());self.assertEqual(len(meta['guides']),3)
    def test_consecutive_jobs_interruption_resume_and_export(self):
        cfg={'iterations':5,'patience':3,'candidate_limit':12,'weights':[0.,1.],
            'fixed_epsilon_jobs':[[100.,.5]],'weighted_plan_limit':30,'epsilon_plan_limit':30,'search_limits':{}}
        with tempfile.TemporaryDirectory() as d,patch('experiments.official_routing.certify',side_effect=validation):
            out=Path(d);prepared=setup()
            partial=run_prepared(cfg,out,101,prepared,sources={'test':'fixed'},stop_after_jobs=1)
            self.assertFalse(partial['complete']);first=next((out/'jobs').glob('*.json'));raw=first.read_bytes();mtime=first.stat().st_mtime_ns
            from src.arc_routing.common import key
            pending=out/'plan-fronts'/('001-'+key(['weighted_sum',1.,None,101])[:12]+'.jsonl')
            pending.write_text('unfinished evidence\n')
            report=run_prepared(cfg,out,101,prepared,sources={'test':'fixed'})
            preserved=list(pending.parent.glob(pending.stem+'.interrupted-*.jsonl'))
            self.assertEqual(len(preserved),1);self.assertEqual(preserved[0].read_text(),'unfinished evidence\n')
            self.assertTrue(report['complete']);self.assertEqual(report['jobs'],3);self.assertEqual(first.read_bytes(),raw);self.assertEqual(first.stat().st_mtime_ns,mtime)
            for f in (out/'jobs').glob('*.json'):
                job=json.loads(f.read_text());self.assertEqual(job['summary']['cache_start_labels'],0)
                self.assertNotIn('tours',job['solutions'][0]);self.assertEqual(job['summary']['stats']['common_initial_solutions'],len(json.loads((out/'initialization.json').read_text())['solutions']))
            with CertifiedStore(out/'solutions.sqlite',json.loads((out/'IDENTITY.json').read_text())) as store:
                refs=json.loads((out/'front.json').read_text());write_array(out/'expanded.json',store.rows(refs))
                self.assertEqual([r['id'] for r in json.loads((out/'expanded.json').read_text())],[r['id'] for r in refs])
            with patch('experiments.official_routing.solve_certified',side_effect=AssertionError('Completed search repeated')):
                self.assertEqual(run_prepared(cfg,out,101,prepared,sources={'test':'fixed'}),report)
            with self.assertRaises(ValueError):run_prepared(cfg,out,101,prepared,sources={'test':'changed'})
