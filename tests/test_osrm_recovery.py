import json,tempfile,unittest,requests
from pathlib import Path
from unittest.mock import patch
from src.arc_routing.osrm_recovery import request_route,ODRequestRejected

def error(code='NoRoute',status=400):
 r=requests.Response();r.status_code=status;r._content=json.dumps({'code':code,'message':'Impossible route between points'}).encode();return requests.HTTPError('fixture',response=r)
class RecoveryTests(unittest.TestCase):
 def call(self,request):
  with tempfile.TemporaryDirectory() as d,patch('src.arc_routing.osrm_recovery.request',side_effect=request):return request_route(Path(d)/'requests','http://local','driving',[[0.,0.],[1.,1.]],{'hints':'bad;bad','radiuses':'0.2;0.2'})
 def test_no_route_hint_recovers_same_points(self):
  calls=[]
  def fn(*args):
   q=args[-1];calls.append(q)
   if 'hints' in q:raise error()
   return {'waypoints':[{'location':[0.,0.],'distance':0},{'location':[1.,1.],'distance':0}]},False
  b,h,a=self.call(fn);self.assertEqual(len(a),2);self.assertEqual(calls[-1]['radiuses'],'0.2;0.2');self.assertNotIn('hints',calls[-1])
 def test_individual_failure_is_bounded(self):
  with self.assertRaises(ODRequestRejected) as c:self.call(lambda *a:(_ for _ in ()).throw(error()))
  self.assertEqual(len(c.exception.attempts),4)
 def test_server_failure_is_not_dropped(self):
  with self.assertRaises(requests.HTTPError):self.call(lambda *a:(_ for _ in ()).throw(error('InternalError',500)))
 def test_incompatible_resnap_never_accepted(self):
  with self.assertRaises(ODRequestRejected):self.call(lambda *a:({'waypoints':[{'location':[.001,0.]},{'location':[1.,1.]}]},False))

 def test_via_all_waypoints_retained_with_single_route_leg(self):
  coords=[[0.,0.],[.5,.5],[1.,1.]]
  with tempfile.TemporaryDirectory() as d,patch('src.arc_routing.osrm_recovery.request',return_value=({'waypoints':[{'location':p} for p in coords],'routes':[{'legs':[{}]}]},True)):
   b,hit,a=request_route(Path(d)/'requests','http://local','walking',coords,{'waypoints':'0;2'})
   self.assertTrue(hit);self.assertEqual(len(a),1)
