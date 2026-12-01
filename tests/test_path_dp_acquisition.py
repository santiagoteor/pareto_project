import unittest
from experiments.path_dp_study import economic_path_ids

class AcquisitionProvenance(unittest.TestCase):
    def test_exact_attempt_survives_summary_tag_replacement(self):
        cat={'paths':{'a':dict(origin=0,destination=1,preferences=['gamma_selector'])},'attempts':[dict(origin=0,destination=1,preference='economic_priority',path_id='a')]}
        self.assertEqual(economic_path_ids(cat,dict(u=0,v=1,paths=['a'])),['a'])
    def test_missing_conflicting_or_wrong_od_provenance_rejected(self):
        cat={'paths':{'a':dict(origin=0,destination=1,preferences=[])},'attempts':[]};pair=dict(u=0,v=1,paths=['a'])
        with self.assertRaises(ValueError):economic_path_ids(cat,pair)
        cat['attempts']=[dict(origin=0,destination=1,preference='economic_priority',path_id='missing')]
        with self.assertRaises(ValueError):economic_path_ids(cat,pair)
        cat['attempts'][0]['path_id']='a';cat['paths']['a']['origin']=2
        with self.assertRaises(ValueError):economic_path_ids(cat,pair)
if __name__=='__main__':unittest.main()
