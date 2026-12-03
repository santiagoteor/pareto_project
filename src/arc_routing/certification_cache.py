"""Case-local bounded cache of exact physical visit replay, not search decisions."""
from collections import OrderedDict, Counter
from copy import deepcopy

class VisitReplayCache:
    def __init__(self,index,max_entries=4096):
        if max_entries<0: raise ValueError('Negative cache capacity')
        self.index=index;self.max_entries=max_entries;self.entries=OrderedDict();self.stats=Counter()
    def __getattr__(self,name):
        return getattr(self.index,name)
    def evaluate(self,keys):
        key=tuple(keys)
        if key in self.entries:
            self.stats['hits']+=1;self.entries.move_to_end(key)
            return deepcopy(self.entries[key])
        self.stats['misses']+=1
        result=self.index.evaluate(key)
        if self.max_entries:
            self.entries[key]=deepcopy(result)
            if len(self.entries)>self.max_entries:
                self.entries.popitem(last=False);self.stats['evictions']+=1
        return result
