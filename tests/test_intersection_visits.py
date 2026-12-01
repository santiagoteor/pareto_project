"""Boundary regression against unchanged full-tour rules, not another visit model."""
import copy,itertools,unittest
from types import SimpleNamespace,MethodType
from unittest.mock import patch
from bootstrap import activate
activate()
from src.spatial.spatial import HistoricalEvaluator
from src.spatial import visits as rules
from src.arc_routing.intersection_visits import PathVisitIndex,visit_counts

def evaluator():
    unit=dict(id='J',type='intersection',nodes=[1,4],signature=[None]*4)
    ev=SimpleNamespace(units={'J':unit},ul=[unit],coords={0:(-2.,0.),1:(0.,0.),2:(2.,0.),3:(0.,2.),4:(0.,0.)},segment_map={'s':{'tags':{}}},visit_options={'ordered_gate_passages':True},rules=rules)
    ev.ordered_gate_pairs=MethodType(HistoricalEvaluator.ordered_gate_pairs,ev)
    ev.visits=MethodType(HistoricalEvaluator.visits,ev)
    return ev

def piece(u=0,v=1,*,inside=True,status='candidate',start=0.,end=2.,state='pending',distance=2.,area=False):
    return dict(u=u,v=v,edge_start_m=start,edge_end_m=end,osrm_m=distance,state=state,segment='s',source_area=area,
                interval=0,evidence=[dict(unit='J',status=status)] if inside else [])

OUT=piece(inside=False,state='accepted')
ENTRY=piece();EXIT=piece(1,2)

class BoundaryVisits(unittest.TestCase):
    def compare(self,parts,ev=None):
        ev=ev or evaluator();index=PathVisitIndex(ev)
        for i,p in enumerate(parts):index.add(i,p)
        actual=index.evaluate(range(len(parts)));expected=ev.visits([p for part in parts for p in part])
        stable=lambda vs:sorted((v['unit'],v['type'],v['accepted'],v['origin_inside'],v['destination_inside'],v['reentry'],v.get('resolution'),v.get('pending_reason')) for v in vs)
        self.assertEqual(stable(actual),stable(expected));self.assertEqual(visit_counts(actual),visit_counts(expected))
        return index,actual
    def test_gate_entry_and_exit_on_different_paths(self):
        _,actual=self.compare([[OUT,ENTRY],[EXIT,OUT]])
        self.assertEqual(visit_counts(actual)['accepted'],{'J':1})
        self.assertEqual(actual[0]['resolution'],'ordered_osm_gate_passage')
    def test_destination_membership_alone_does_not_confirm_a_passage(self):
        a=piece(status='context_accepted',end=1.)
        b=piece(1,2,status='context_accepted',start=1.)
        _,actual=self.compare([[OUT,a],[b,OUT]])
        self.assertEqual(visit_counts(actual),dict(accepted={},pending={'J':1}))
    def test_zero_distance_chain_and_unknown_chain_differ(self):
        zero=piece(1,1,start=0,end=0,distance=0,state='zero_distance')
        _,actual=self.compare([[OUT,ENTRY],[zero],[EXIT,OUT]])
        self.assertEqual(visit_counts(actual)['accepted'],{'J':1})
        unknown=piece(inside=False,state='unmatched_physical',distance=0)
        _,actual=self.compare([[OUT,ENTRY],[unknown],[EXIT,OUT]])
        self.assertEqual(visit_counts(actual),dict(accepted={},pending={'J':1}))
    def test_hub_origin_return_repeated_passages_and_same_arm_return(self):
        c=lambda p:dict(p,evidence=[dict(unit='J',status='context_accepted')])
        _,actual=self.compare([[c(EXIT),OUT],[c(ENTRY)]])
        self.assertEqual(visit_counts(actual)['accepted'],{'J':1})
        self.assertTrue(actual[0]['origin_inside']);self.assertTrue(actual[-1]['destination_inside'])
        path=[OUT,c(ENTRY),c(piece(1,0)),OUT]
        index,actual=self.compare([path,path,[],path])
        self.assertEqual(visit_counts(actual)['accepted'],{'J':3})
        self.assertTrue(all(v['type']=='return_same_arm' for v in actual))
        self.assertEqual([v['reentry'] for v in actual],[False,True,True])
        self.assertEqual(visit_counts(index.evaluate([0,0]))['accepted'],{'J':2})
    def test_levels_contours_and_colocated_distinct_nodes_remain_pending(self):
        ev=evaluator();ev.segment_map['s']['tags']={'layer':'0'}
        _,actual=self.compare([[OUT,ENTRY],[EXIT,OUT]],ev)
        self.assertEqual(visit_counts(actual)['pending'],{'J':1})
        _,actual=self.compare([[OUT,dict(ENTRY,source_area=True)],[dict(EXIT,source_area=True),OUT]])
        self.assertEqual(visit_counts(actual)['pending'],{'J':1})
        _,actual=self.compare([[OUT,ENTRY],[piece(4,2),OUT]])
        self.assertEqual(visit_counts(actual)['pending'],{'J':1})
    def test_all_partitions_and_empty_legs_preserve_events(self):
        full=[OUT,ENTRY,piece(1,1,start=0,end=0,distance=0,state='zero_distance'),EXIT,OUT,ENTRY,EXIT,OUT]
        for cuts in range(1<<(len(full)-1)):
            parts=[];start=0
            for i in range(len(full)-1):
                if cuts&(1<<i):parts.append(full[start:i+1]);start=i+1
            parts.extend([full[start:],[]]);self.compare(parts)
    def test_evaluation_uses_only_cached_boundary_facts(self):
        index,expected=self.compare([[OUT,ENTRY],[EXIT,OUT]])
        index.ev=None
        with patch('builtins.open',side_effect=AssertionError('No files during evaluation')):
            self.assertEqual(index.evaluate([0,1]),expected)
        with self.assertRaises(ValueError):index.add(0,[])

if __name__=='__main__':unittest.main()
