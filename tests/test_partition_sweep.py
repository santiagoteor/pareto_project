import unittest,random
from bootstrap import activate
activate()
from src.arc_routing.combined_history import require_partition
class SweepTests(unittest.TestCase):
 def test_same_overlap_decisions_including_zero_length_and_tolerance(self):
  rng=random.Random(42)
  for trial in range(300):
   intervals=[]
   for _ in range(rng.randrange(1,18)):
    a=rng.randrange(100)/10;b=a+rng.choice([0.,1e-8,1e-6,1e-5,.2,2.]);intervals.append(dict(start_m=a,end_m=b,type='corridor',unit='C'))
   old=any(min(a['end_m'],b['end_m'])-max(a['start_m'],b['start_m'])>1e-6 for i,a in enumerate(intervals) for b in intervals[i+1:])
   cat={'paths':{'p':dict(distance_m=20.,unit_lengths_m={'C':sum(r['end_m']-r['start_m'] for r in intervals)})}};part=dict(source='test',assignment_policy='test',paths={'p':intervals})
   if old:
    with self.assertRaisesRegex(ValueError,'Overlapping'):require_partition(cat,part)
   else:require_partition(cat,part)
if __name__=='__main__':unittest.main()
