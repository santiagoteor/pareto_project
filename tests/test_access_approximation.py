import unittest
from types import SimpleNamespace
from bootstrap import activate
activate()
from src.arc_routing.intersection_visits import PathVisitIndex,CirculationEpisode
class AccessApproximationTests(unittest.TestCase):
 def test_fragmented_crossing_is_one_visit(self):
  e=object.__new__(PathVisitIndex);e.visit_policy='circulation'
  p=dict(evidence=[dict(unit='P',status='context_accepted')],approved_spatial_approximation=True,osrm_m=3.)
  fact=e.fact(p,{'id':'P'});state=CirculationEpisode(origin=True);state.feed([fact,fact,fact]);self.assertTrue(state.finish(destination=True)['accepted'])
 def test_zero_motion_is_not_a_visit(self):
  e=object.__new__(PathVisitIndex);e.visit_policy='circulation';p=dict(evidence=[dict(unit='P',status='context_accepted')],approved_spatial_approximation=True,osrm_m=0.)
  state=CirculationEpisode(origin=True);state.feed([e.fact(p,{'id':'P'})]);self.assertIsNone(state.finish(destination=True))
 def test_real_exit_and_reentry_are_two_episodes(self):
  e=object.__new__(PathVisitIndex);e.visit_policy='circulation';p=dict(evidence=[dict(unit='P',status='context_accepted')],approved_spatial_approximation=True,osrm_m=4.)
  from src.arc_routing.intersection_visits import compress
  summary=compress([e.fact(p,{'id':'P'}),None,e.fact(p,{'id':'P'})],CirculationEpisode)
  self.assertIsNone(summary.whole);self.assertEqual(len(summary.interior),0);self.assertTrue(summary.head);self.assertTrue(summary.tail)
  e.episode_type=CirculationEpisode;e.paths={'x':(compress([None],CirculationEpisode),{'P':summary})}
  events=e.evaluate(['x']);self.assertEqual(len(events),2);self.assertTrue(all(v['accepted'] for v in events))
  # The end of x and start of x are contiguous inside the same intersection.
  self.assertEqual(len(e.evaluate(['x','x'])),3)
  continuous=compress([e.fact(p,{'id':'P'})],CirculationEpisode)
  e.paths={'a':(compress([None],CirculationEpisode),{'P':continuous}),'b':(compress([None],CirculationEpisode),{'P':continuous})}
  self.assertEqual(len(e.evaluate(['a','b'])),1)
if __name__=='__main__':unittest.main()
