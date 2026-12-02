"""Versioned synthetic-demand service contract; no OSRM requests."""
import unittest
from pathlib import Path
from bootstrap import activate
activate()
from src.arc_routing.catalogue import acquire

class VersionedServicePoints(unittest.TestCase):
 def instance(self):
  clients=[dict(Longitude=2+i/1000,Latitude=41.,Demand=q) for i,q in enumerate([6,11,8,7,9,5,8,6])]
  coords=[(2.,41.)]+[(c['Longitude'],c['Latitude']) for c in clients]
  return dict(depot=dict(lon=2.,lat=41.),clients=clients,service_points={'driving':[dict(postal=list(q),location=list(q),distance_m=0.) for q in coords]})
 def test_explicit_points_avoid_original_frozen_lookup(self):
  instance=self.instance();cat=acquire(instance,'driving',{},None,{},Path('.'),None,None)
  self.assertEqual(len(cat['snaps']),9);self.assertEqual(sum(c['Demand'] for c in instance['clients']),60)
 def test_inconsistent_postal_identity_rejected(self):
  instance=self.instance();instance['service_points']['driving'][1]['postal'][0]+=0.01
  with self.assertRaisesRegex(ValueError,'Versioned service points'):acquire(instance,'driving',{},None,{},Path('.'),None,None)
 def test_missing_service_point_rejected(self):
  instance=self.instance();instance['service_points']['driving'].pop()
  with self.assertRaisesRegex(ValueError,'Versioned service points'):acquire(instance,'driving',{},None,{},Path('.'),None,None)
if __name__=='__main__':unittest.main()
