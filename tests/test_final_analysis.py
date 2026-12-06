import unittest
from src.reporting.final_analysis import budget_rows,choose,summarize

def row(c,h,i):return dict(id=i,physical=i,objectives=[c,h])
class FinalAnalysisTests(unittest.TestCase):
 def test_no_interpolation_or_missing_zero(self):
  x=dict(case='N8-B10-driving',seed=101,fronts=dict(A=[row(100,10,'a')],B=[row(105,5,'b')],C=[row(110,4,'c')]))
  r=budget_rows(x);self.assertEqual(len(r),8);self.assertFalse(r[0]['available']);self.assertIsNone(r[0]['H']);self.assertEqual(r[4]['H'],5);self.assertIsNone(r[5]['H']);self.assertEqual(r[7]['additional_integrated_H_benefit'],1)
 def test_zero_reference_is_not_divided(self):
  x=dict(case='x',seed=1,fronts=dict(A=[row(1,0,'a')],B=[row(1,0,'b')],C=[]))
  r=budget_rows(x);self.assertIsNone(r[0]['relative_H_reduction']);self.assertEqual(r[0]['absolute_H_reduction'],0);self.assertFalse(r[1]['available'])
 def test_tied_vectors_preserve_witnesses(self):
  a,b=row(1,1,'a'),row(1,1,'b');self.assertEqual(choose([b,a],1)['id'],'a');self.assertEqual(len([a,b]),2)
 def test_paired_groups_not_pooled(self):
  r=summarize([dict(case='x',H=1),dict(case='x',H=3),dict(case='y',H=100)],['case'],['H']);self.assertEqual(r[0]['median'],2);self.assertEqual(r[1]['n'],1)
if __name__=='__main__':unittest.main()
