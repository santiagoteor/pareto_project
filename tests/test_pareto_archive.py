import itertools
import random
import tempfile
import unittest
from pathlib import Path
from bootstrap import activate
activate()
from framework import dominates
from experiments.path_dp_study import archive_add
from src.arc_routing.pareto_archive import ParetoArchive
from src.arc_routing.result_stream import iter_rows, write_array


def row(i, c, h, feasible=True):
    return dict(id=str(i), objectives=[c,h], feasible=feasible,
                tours=[dict(path_ids=['physical-'+str(i)])])

class ArchiveTests(unittest.TestCase):
    def compare(self, rows):
        original=[]; grouped=ParetoArchive()
        for r in rows:
            original=archive_add(original,r); grouped.add(r)
            self.assertEqual(original,grouped.values())
            self.assertEqual(sum(map(len,grouped.groups.values())),len(original))
        return grouped

    def test_strict_ties_duplicates_and_payload_identity(self):
        rows=[row(0,2,2),row(1,1,3),row(2,1,3),row(1,1,3),
              row(0,4,0),row(3,0,0),row(4,99,99,False)]
        a=self.compare(rows)
        self.assertIs(a.values()[0], rows[-2])
        a=self.compare([row(0,1,1),row(1,1,1)])
        self.assertEqual(len(a),2);self.assertEqual(len(a.groups),1)

    def test_tolerance_all_orders_and_nontransitivity(self):
        # a dominates b, b dominates c, a does not dominate c.
        a=row('a',0,2e-9);b=row('b',2e-9,1e-9);c=row('c',4e-9,0)
        self.assertTrue(dominates(a['objectives'],b['objectives']))
        self.assertTrue(dominates(b['objectives'],c['objectives']))
        self.assertFalse(dominates(a['objectives'],c['objectives']))
        results=set()
        for sequence in itertools.permutations([a,b,c]):
            results.add(tuple(r['id'] for r in self.compare(sequence).values()))
        self.assertGreater(len(results),1)
        for delta in [0,5e-10,1e-9,1.00001e-9,2e-9]:
            for seq in itertools.permutations([row(0,1,1),row(1,1+delta,1+delta),row(2,0,4)]):
                self.compare(seq)

    def test_seeded_random_every_insertion_and_duplicate_ids(self):
        for seed in range(20):
            rng=random.Random(seed)
            self.compare([row(rng.randrange(50),rng.randrange(7)+rng.choice([0,5e-10,1e-9,2e-9]),rng.randrange(7)+rng.choice([0,5e-10,1e-9,2e-9])) for _ in range(300)])

    def test_methods_epsilon_and_stream_roundtrip(self):
        rows=[row(i,10-i,i) for i in range(12)]
        admissible=[r for r in rows if r['objectives'][1]<=4+1e-8]
        self.assertEqual(len(self.compare(admissible)),5)
        self.compare(rows+admissible)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'front.json';write_array(p,iter(rows))
            self.assertEqual(list(iter_rows(p,'item')),rows)
            p.write_text('{"front":'+p.read_text()+',"complete":true}')
            self.assertEqual(list(iter_rows(p)),rows)

    def test_exact_tie_dominance_work(self):
        a=self.compare([row(i,1,2) for i in range(1000)])
        self.assertEqual(a.stats['dominance_calls'],0)


class StreamTests(unittest.TestCase):
    def test_metadata_and_physical_order_across_jobs(self):
        import json
        from src.arc_routing.result_stream import job_metadata,consolidate_jobs,selected_rows
        rows=[row(0,2,2),row(1,1,3),row(2,1,3),row(1,1,3),row(0,4,0)]
        with tempfile.TemporaryDirectory() as d:
            records=[]
            for i,rs in enumerate([rows[:3],rows[3:]]):
                f=Path(d)/str(i);f.write_text(json.dumps(dict(complete=True,method='weighted_sum',front=rs,exploration_front=rs,validation=dict(ok=True),history=[dict(front=rs)])))
                m=job_metadata(f)
                self.assertEqual(m,dict(complete=True,method='weighted_sum',validation=dict(ok=True)))
                records.append(dict(_job_file=str(f)))
            archive=consolidate_jobs(records)
            expected=[]
            for r in rows:expected=archive_add(expected,r)
            self.assertEqual(list(selected_rows(records,archive)),expected)
            self.assertEqual(list(selected_rows(records,consolidate_jobs(records,prefix='exploration_front.item'),prefix='exploration_front.item')),expected)

    def test_failed_stream_write_preserves_previous_file(self):
        with tempfile.TemporaryDirectory() as d:
            f=Path(d)/'front.json';f.write_text('[1]')
            with self.assertRaises(ValueError):write_array(f,[dict(x=float('nan'))])
            self.assertEqual(f.read_text(),'[1]')
            self.assertEqual(list(Path(d).iterdir()),[f])
