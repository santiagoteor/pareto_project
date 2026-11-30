"""Focused exact full-leg certificate regressions, no routing requests."""
import copy,unittest
from bootstrap import activate
activate()
from src.arc_routing.catalogue import continuation_valid,terminal
from src.arc_routing.common import key
from scripts.certify_full_path_pairs import signature
class CertificateTests(unittest.TestCase):
 def setUp(self):
  self.leg=dict(annotation=dict(nodes=[1,2],distance=[2.0],duration=[1.0]),distance=2.0,duration=1.0,steps=[dict(geometry=dict(coordinates=[[0,0],[1,1]]))])
  self.path=dict(body=dict(routes=[dict(geometry=dict(coordinates=[[0,0],[1,1]]),legs=[self.leg])]))
  self.cat=dict(paths=dict(a=self.path,b=self.path),transitions={})
 def test_strict_identity(self):
  for field in ['nodes','distance','duration']:
   x=copy.deepcopy(self.leg);x['annotation'][field][0]+=1;self.assertNotEqual(signature(x),signature(self.leg))
  x=copy.deepcopy(self.leg);x['steps'][0]['geometry']['coordinates'][0][0]=.1;self.assertNotEqual(signature(x),signature(self.leg))
 def test_missing_and_wrong_pairs_rejected(self):
  self.assertFalse(continuation_valid(self.cat,8,'a','b'));self.cat['path_transitions']={key([8,'a','b']):dict(valid=True,kind='exact_full_path_pair')};self.assertTrue(continuation_valid(self.cat,8,'a','b'));self.assertFalse(continuation_valid(self.cat,7,'a','b'));self.assertFalse(continuation_valid(self.cat,8,'b','a'))
 def test_legacy_unchanged(self):
  self.cat['transitions'][key([8,terminal(self.path,True),terminal(self.path,False)])]=dict(valid=True);self.assertTrue(continuation_valid(self.cat,8,'a','b'))
if __name__=='__main__':unittest.main()
