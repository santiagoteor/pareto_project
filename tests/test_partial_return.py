import unittest
from src.arc_routing.intersection_visits import Fact,CirculationEpisode,Episode
from src.arc_routing.combined_history import freeze,thaw

class TestPartialReturn(unittest.TestCase):
    def test_return(self):
        a=Fact(True,False,partial_arm=('edge','a','b',7.,8.))
        b=Fact(True,False,partial_arm=('edge','b','a',8.,7.))
        e=CirculationEpisode();e.feed([a]);e=thaw(freeze(e));e.feed([b]);self.assertEqual(e.finish()['resolution'],'verified_partial_lineage_return')
        for seq in ([a],[a,a],[a,Fact(False,True),b],[a,Fact(True,False),b],[a,Fact(True,False,partial_arm=('other','b','a',8.,7.))]):
            e=CirculationEpisode();e.feed(seq);self.assertFalse(e.finish()['accepted'])
        e=CirculationEpisode();e.feed([a,b]);self.assertFalse(e.finish(destination=True)['accepted'])
        e=Episode();e.feed([a,b]);self.assertFalse(e.finish()['accepted'])
    def test_single_physical_group_is_not_excluded_by_membership_count(self):
        from types import SimpleNamespace
        from src.arc_routing.intersection_visits import PathVisitIndex
        idx=object.__new__(PathVisitIndex);idx.visit_policy='circulation';idx.edges={}
        idx.ev=SimpleNamespace(coords={'a':(0,0),'b':(10,0)},segment_map={'s':{'tags':{}}})
        unit=dict(id='P',nodes=['central-node'],signature=[None]*4)
        idx.ev.units={'P':dict(unit,type='intersection')}
        p=dict(evidence=[dict(unit='P',status='lineage')],u='a',v='b',edge_start_m=2.,edge_end_m=3.,segment='s',source_area=False,state='accepted',osrm_m=1.)
        a=idx.fact(p,unit);p.update(u='b',v='a',edge_start_m=7.,edge_end_m=8.);b=idx.fact(p,unit)
        e=CirculationEpisode();e.feed([a,b]);self.assertEqual(e.finish()['resolution'],'verified_partial_lineage_return')
    def test_stationary(self):
        e=CirculationEpisode();e.feed([Fact(True,False,positive=False)]);self.assertIsNone(e.finish())
if __name__=='__main__':unittest.main()
