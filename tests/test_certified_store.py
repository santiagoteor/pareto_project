import copy,json,tempfile,unittest
from pathlib import Path
from src.arc_routing.certified_store import CertifiedStore,physical_identity


def row(path='p',cost=1.):
    return {'id':path,'plan':[[1]],'tours':[{'order':[1],'path_ids':[path],'cost_eur':cost}],
        'path_ids':[path],'objectives':[cost,2.],'feasible':True,'distance_m':1.,'duration_min':1.,'travel_duration_s':1.}


def valid(rows):
    for r in rows:r['independent_replay']='passed'
    return {'validated_solutions':len(rows),'cost_error':0.,'historical_error':0.}


class StoreTests(unittest.TestCase):
    def test_exact_identity_not_objective_equality_and_safe_hit(self):
        with tempfile.TemporaryDirectory() as d:
            with CertifiedStore(Path(d)/'rows.sqlite',{'domain':'a'}) as s:
                a=row();b=row('parallel');before=copy.deepcopy(a)
                refs=s.certify([a,b,a],valid)
                self.assertEqual(s.integrity(),2);self.assertEqual(a,before)
                self.assertNotEqual(refs[0]['physical'],refs[1]['physical'])
                self.assertEqual(s.stats['new_certifications'],2);self.assertEqual(s.stats['certificate_hits'],1)
                self.assertTrue(all(r['independent_replay']=='passed' for r in s.rows(refs)))
                bad=copy.deepcopy(a);bad['objectives'][0]=99.
                with self.assertRaises(ValueError):s.certify([bad],valid)
    def test_rollback_resume_closed_and_domain_change(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'rows.sqlite'
            with CertifiedStore(path,{'domain':'a'}) as s:
                s.certify([row()],valid)
                def fail(rows):raise InterruptedError('Injected interrupted replay')
                with self.assertRaises(InterruptedError):s.certify([row('new')],fail)
                self.assertEqual(s.integrity(),1)
            with CertifiedStore(path,{'domain':'a'}) as s:
                s.certify([row()],lambda r: self.fail('Completed replay repeated'))
                self.assertEqual(s.stats['certificate_hits'],1)
            with self.assertRaises(ValueError):CertifiedStore(path,{'domain':'changed'})
    def test_no_unvalidated_insert_or_corrupt_reference(self):
        with tempfile.TemporaryDirectory() as d:
            with CertifiedStore(Path(d)/'r.sqlite',{'d':1}) as s:
                with self.assertRaises(ValueError):s.certify([row()],lambda r:{})
                self.assertEqual(s.integrity(),0)
                refs=s.certify([row()],valid);refs[0]['objectives']=[0,0]
                with self.assertRaises(ValueError):list(s.rows(refs))

    def test_partial_batch_recovery_and_malformed_claims(self):
        with tempfile.TemporaryDirectory() as d:
            path=Path(d)/'r.sqlite';calls=[]
            def interrupted(rows):
                calls.append(len(rows))
                if len(calls)==2:raise InterruptedError('After first committed batch')
                return valid(rows)
            with CertifiedStore(path,{'d':1}) as store:
                with self.assertRaises(InterruptedError):store.certify([row(str(i)) for i in range(70)],interrupted)
                self.assertEqual(store.integrity(),64)
            with CertifiedStore(path,{'d':1}) as store:
                store.certify([row(str(i)) for i in range(70)],valid)
                self.assertEqual(store.integrity(),70);self.assertEqual(store.stats['certificate_hits'],64)
                bad=row();bad['tours'][0]['order']=[2]
                with self.assertRaises(ValueError):store.certify([bad],valid)
                bad=row();bad['path_ids']=['other']
                with self.assertRaises(ValueError):store.certify([bad],valid)
