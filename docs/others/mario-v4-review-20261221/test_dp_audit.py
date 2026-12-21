"""Tiny fixed-plan exhaustive checks; no OSRM, fitting or heuristic optimization."""
from pathlib import Path
import sys,importlib.util,itertools,unittest,json,hashlib,math
R=Path(__file__).resolve().parents[3];sys.path.insert(0,str(R))
import tests.test_combined_history as fixtures
fixture=fixtures.fixture
from tests.test_rate_integration import bundle
from src.arc_routing.combined_history import CombinedFixedPlanDP

def nd(values):
 values=set((float(x[0]),float(x[1])) for x in values)
 return {a for a in values if not any(b!=a and b[0]<=a[0] and b[1]<=a[1] for b in values)}
class Audit(unittest.TestCase):
 def test_frozen_kernels_against_full_enumeration(self):
  cat_name='src.arc_routing.catalogue';oldcat=sys.modules[cat_name];base_name='src.arc_routing.path_dp';comb_name='src.arc_routing.combined_history';oldbase=sys.modules[base_name];oldcomb=sys.modules[comb_name]
  self.results=[]
  try:
   for name in ['scientific-final-20261205-unified-r3','scientific-final-20261205-b04-recovery','scientific-final-20261205-pending-recovery-r4','scientific-final-20261206-logical-od-recovery-r7']:
    root=R/'research/runtime-snapshots'/name
    for module,file in [(cat_name,'catalogue.py'),(base_name,'path_dp.py'),(comb_name,'combined_history.py')]:
     spec=importlib.util.spec_from_file_location(module,root/'src/arc_routing'/file);m=importlib.util.module_from_spec(spec);sys.modules[module]=m;spec.loader.exec_module(m)
    engine_class=sys.modules[comb_name].CombinedFixedPlanDP
    for capacity,maximum in [(2,480),(2,9),(1,480)]:
     for exclude in [False,True]:
      cat,inst,rule,idx,receipt=fixture(3);rule.capacity=capacity;rule.maximum_duration_min=maximum
      # Binary-exact synthetic coefficients avoid confounding pruning with sum association.
      for j,(pid,path) in enumerate(cat['paths'].items()):
       length=125.*(1+j%3);path.update(travel_cost_eur=round(path['travel_cost_eur']*4)/4,duration_s=15.*(1+j%4),unit_lengths_m={'C':length},distance_m=500.)
       receipt['paths'][pid]=[dict(start_m=0.,end_m=length,type='corridor',unit='C'),dict(start_m=length,end_m=500.,type='intersection',unit='J')]
      plan=[[1],[2,3]] if capacity==2 else [[1],[2],[3]]
      engine=engine_class(bundle(),cat,inst,rule,visit_index=idx,exclude_origin=exclude,partition=receipt)
      expected=nd(fixtures.CombinedTests().brute(cat,rule,idx,receipt,plan,exclude));actual=nd((x.cost,x.history) for x in engine.plan_front(plan))
      self.assertEqual(len(expected),len(actual));self.assertTrue(all(any(math.isclose(a[0],b[0],rel_tol=0,abs_tol=1e-12) and math.isclose(a[1],b[1],rel_tol=0,abs_tol=1e-12) for b in actual) for a in expected),(name,capacity,maximum,exclude));self.results.append(dict(runtime=name,capacity=capacity,duration_limit=maximum,exclude_origin=exclude,vectors=len(actual),equal=True))
    # Resource dominance must keep the shorter but costlier prefix.
    label=sys.modules[base_name].Label;engine=engine_class(bundle(),cat,inst,rule,visit_index=idx,exclude_origin=True,partition=receipt);bucket=[]
    a=engine.initial_label(1,8);b=engine.initial_label(2,1);engine.insert(bucket,a);engine.insert(bucket,b);self.assertEqual(len(bucket),2)
   Path(__file__).with_name('DP_TEST_RESULTS.json').write_text(json.dumps(self.results,indent=2),encoding='utf-8')
  finally:sys.modules[base_name]=oldbase;sys.modules[comb_name]=oldcomb;sys.modules[cat_name]=oldcat
 def test_boundary_and_equal_vector_regressions(self):
  for name in ['test_streaming_matches_full_composer_all_partitions','test_unknown_origin_reentry_levels','test_same_last_path_different_open_visit_changes_front','test_strict_missing_rates_and_partition']:
   getattr(fixtures.CombinedTests(),name)()
if __name__=='__main__':unittest.main(verbosity=2)