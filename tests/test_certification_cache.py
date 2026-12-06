import unittest
from src.arc_routing.certification_cache import VisitReplayCache
class Index:
    def __init__(self):self.calls=0
    def evaluate(self,keys):
        self.calls+=1
        return [{'path':k,'accepted':True} for k in keys]
class CacheTests(unittest.TestCase):
    def test_exact_order_and_copy(self):
        i=Index();c=VisitReplayCache(i,2)
        a=c.evaluate(['a','b']);a[0]['accepted']=False
        self.assertEqual(c.evaluate(['a','b']),[{'path':'a','accepted':True},{'path':'b','accepted':True}])
        self.assertEqual(i.calls,1)
        self.assertNotEqual(c.evaluate(['b','a']),c.evaluate(['a','b']))
    def test_eviction_and_disabled(self):
        i=Index();c=VisitReplayCache(i,1)
        c.evaluate(['a']);c.evaluate(['b']);c.evaluate(['a'])
        self.assertEqual(i.calls,3);self.assertEqual(c.stats['evictions'],2)
        c=VisitReplayCache(i,0);c.evaluate(['a']);c.evaluate(['a']);self.assertEqual(i.calls,5)
    def test_isolation(self):
        i=Index();j=Index();VisitReplayCache(i).evaluate(['a']);VisitReplayCache(j).evaluate(['a'])
        self.assertEqual((i.calls,j.calls),(1,1))
