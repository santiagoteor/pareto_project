"""Ordered incremental archive, exact objective groups and all physical witnesses.

Matches path_dp_study.archive_add, including its nontransitive 1e-9 tolerance,
ID replacement order and rejection-before-removal behavior. No rounding/sorting.
Payloads are borrowed, not copied; callers must not mutate IDs or objectives.
"""
from collections import Counter
from framework import dominates

class ParetoArchive:
    def __init__(self, rows=(), *, predicate=dominates):
        self.groups = {}
        self.rows = {}
        self.predicate = predicate
        self.stats = Counter()
        self.extend(rows)

    def _dominates(self, a, b):
        self.stats['dominance_calls'] += 1
        return self.predicate(a, b)

    def add(self, row):
        self.stats['insertions'] += 1
        if not row['feasible']:
            return False
        vector = tuple(row['objectives'])
        # An existing exact group is already mutually nondominated with the
        # surviving groups. This shortcut is not valid for approximate groups.
        if vector not in self.groups:
            if any(self._dominates(old, vector) for old in self.groups):
                return False
            for old in list(self.groups):
                if self._dominates(vector, old):
                    for identity in self.groups.pop(old):
                        del self.rows[identity]
        identity = row['id']
        if identity in self.rows:
            old = tuple(self.rows[identity]['objectives'])
            self.groups[old].remove(identity)
            if not self.groups[old]:
                del self.groups[old]
            # Original list removal + append moves repeated IDs to the end.
            del self.rows[identity]
        self.groups.setdefault(vector, set()).add(identity)
        self.rows[identity] = row
        return True

    def extend(self, rows):
        for row in rows:
            self.add(row)
        return self

    def values(self):
        return list(self.rows.values())

    def __len__(self):
        return len(self.rows)
