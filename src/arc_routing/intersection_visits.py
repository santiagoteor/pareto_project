"""Compose cached visits across OD boundaries; no geometry or I/O in evaluation.

Interior episodes are final. Only unfinished head/tail episodes retain small
entry/exit facts. Unknown support never proves an exit or an extra reentry.
This does not add a nodal term to the historical objective.
"""
from dataclasses import dataclass
from math import dist
from src.spatial.visits import classify_visit

UNKNOWN={'unmatched_physical','uncertain_geometry'}

@dataclass(frozen=True,slots=True)
class Fact:
    inside:bool
    uncertain:bool
    entry:tuple|None=None
    exit:tuple|None=None
    gate_entry:tuple|None=None
    gate_exit:tuple|None=None
    positive:bool=True
    partial_arm:tuple|None=None

class Episode:
    """One open episode: entry/exit and unmatched gates across zero-distance gaps."""
    def __init__(self,origin=False):
        self.origin=origin;self.inside=False;self.unknown=False;self.pending=False
        self.entry=self.exit=None;self.first_pair=self.last_pair=None
        self.waiting={};self.position=0
    def feed(self,facts):
        for f in facts:
            self.inside|=f.inside;self.unknown|=not f.inside;self.pending|=f.uncertain
            if self.entry is None and f.entry is not None:self.entry=f.entry
            if f.exit is not None:self.exit=f.exit
            if f.gate_exit is not None:
                for position,entry in self.waiting.pop(f.gate_exit[0],[]):
                    pair=(position,entry,f.gate_exit)
                    if self.first_pair is None or position<self.first_pair[0]:self.first_pair=pair
                    if self.last_pair is None or position>self.last_pair[0]:self.last_pair=pair
            # A positive traversal breaks gate adjacency after its own exit.
            if f.positive:self.waiting.clear()
            if f.gate_entry is not None:
                node=f.gate_entry[0];item=(self.position,f.gate_entry)
                previous=self.waiting.get(node)
                self.waiting[node]=[previous[0],item] if previous else [item,item]
            self.position+=1
    def finish(self,destination=False):
        if not self.inside:return None
        eligible=bool(self.entry or self.exit or self.origin or destination) and not self.pending
        typ=classify_visit(self.origin,destination,self.entry,self.exit,eligible,self.pending)
        resolution='legacy_confirmed' if typ!='pending' else 'pending'
        if typ=='pending' and not self.unknown and not self.origin and not destination and self.first_pair:
            typ=classify_visit(False,False,self.first_pair[1],self.last_pair[2],True)
            resolution='ordered_osm_gate_passage'
        reason=None if typ!='pending' else ('unmatched_geometry_gap' if self.unknown else 'origin_destination_membership_uncertain' if self.origin or destination else 'no_verified_entry_exit_pair')
        return dict(type=typ,accepted=typ!='pending',origin_inside=self.origin,destination_inside=destination,
                    resolution=resolution,pending_reason=reason)

class CirculationEpisode(Episode):
    """Approved circulation rule; legacy Episode stays unchanged for old evidence."""
    def __init__(self,origin=False):
        super().__init__(origin);self.motion=False;self.partial_arms=()
    def feed(self,facts):
        facts=tuple(facts)
        self.motion|=any(f.inside and f.positive for f in facts)
        for f in facts:
            if f.positive:
                if self.partial_arms is not None:
                    self.partial_arms=(*self.partial_arms,f.partial_arm) if f.partial_arm is not None and len(self.partial_arms)<2 else None
        super().feed(facts)
    def finish(self,destination=False):
        if not self.motion:return None  # Stationary membership is not a visit.
        event=super().finish(destination)
        if (event and not event['accepted'] and not self.origin and not destination
                and not self.unknown and not self.pending and self.partial_arms
                and len(self.partial_arms)==2):
            a,b=self.partial_arms
            # Same original edge, opposite directions, identical traversed subinterval.
            if a[:3]==(b[0],b[2],b[1]) and abs(a[3]-b[4])<=1e-6 and abs(a[4]-b[3])<=1e-6:
                event.update(type='return_same_arm',accepted=True,resolution='verified_partial_lineage_return',pending_reason=None)
        if event and destination and not self.origin and self.entry is None:
            event.update(type='pending',accepted=False,resolution='pending',pending_reason='destination_without_verified_entry')
        return event

@dataclass(frozen=True,slots=True)
class BoundarySummary:
    whole:tuple|None  # None means that a verified outside piece separates ends.
    head:tuple=()
    tail:tuple=()
    interior:tuple=()

def compress(facts,episode_type=Episode):
    """None is an outside separator. Keep raw facts only at open path ends."""
    outside=[i for i,f in enumerate(facts) if f is None]
    if not outside:return BoundarySummary(whole=tuple(facts))
    first,last=outside[0],outside[-1];interior=[];run=[]
    for f in facts[first+1:last+1]:
        if f is None:
            state=episode_type();state.feed(run);event=state.finish()
            if event:interior.append(event)
            run=[]
        else:run.append(f)
    return BoundarySummary(None,tuple(facts[:first]),tuple(facts[last+1:]),tuple(interior))

class PathVisitIndex:
    """Immutable per-path summaries, intended to be bound to one support version.

    Keys must include profile/provenance when shared across modal catalogues.
    Precomputation reads existing directed OSM nodes and literal level tags only.
    """
    def __init__(self,evaluator,*,visit_policy="legacy",endpoint_rule="canonical"):
        if endpoint_rule not in ("canonical","adaptive"):raise ValueError("Unknown endpoint rule")
        self.endpoint_rule=endpoint_rule
        if visit_policy not in ("legacy","circulation"):raise ValueError("Unknown visit policy")
        self.visit_policy=visit_policy;self.episode_type=CirculationEpisode if visit_policy=="circulation" else Episode
        if not evaluator.visit_options.get('ordered_gate_passages'):raise ValueError('This composer requires the existing ordered-gate visit contract')
        self.ev=evaluator;self.paths={};self.edges={};self.pieces=0;self.boundary_facts=0
    def fact(self,p,unit):
        evidence=next((e for e in p['evidence'] if e['unit']==unit['id'] and (self.visit_policy=='legacy' or e['status']!='rejected')),None)
        if evidence is None:return Fact(False,True,positive=p['osrm_m']>1e-8) if p['state'] in UNKNOWN else None
        if p.get('approved_spatial_approximation'):
            # Approved bounded spatial projection supplies episode entry/exit
            # witnesses, not new OSM connectivity. Composition remains unchanged.
            return Fact(True,False,('approved_spatial_entry',unit['id']),('approved_spatial_exit',unit['id']),positive=p['osrm_m']>1e-8)
        u,v=p['u'],p['v'];length=self.edges.setdefault((u,v),dist(self.ev.coords[u],self.ev.coords[v]))
        a,b=p['edge_start_m'],p['edge_end_m'];low=max(0.,min(length,min(a,b)));high=max(0.,min(length,max(a,b)))
        # Equivalent endpoint tests on the existing straight directed edge;
        # no new tolerance, buffer, snapping or level normalization.
        tolerance=.2 if self.endpoint_rule=="canonical" else min(5.,max(1.,.01*length))
        entry=(v,u) if v in unit['nodes'] and length-high<=tolerance else None
        exit=(u,v) if u in unit['nodes'] and low<=tolerance else None
        segment=self.ev.segment_map.get(p.get('segment'))
        eligible=bool(segment and not p.get('source_area') and p['state'] not in UNKNOWN|{'zero_distance'}
                      and tuple(segment['tags'].get(k) for k in ('layer','level','bridge','tunnel'))==tuple(unit['signature']))
        gin=(v,u) if eligible and v in unit['nodes'] and abs(b-length)<=tolerance else None
        gout=(u,v) if eligible and u in unit['nodes'] and a<=tolerance else None
        partial=None
        if (self.visit_policy=='circulation' and eligible and p['state']=='accepted'
                and evidence['status']=='lineage' and entry is None and exit is None
                and gin is None and gout is None and 0<a<b<length and p['osrm_m']>1e-8):
            partial=(p['segment'],u,v,a,b) if u<v else (p['segment'],u,v,length-a,length-b)
        return Fact(True,evidence['status'] not in ('lineage','context_accepted'),entry,exit,gin,gout,p['osrm_m']>1e-8,partial)
    def add(self,key,ledger):
        if key in self.paths:raise ValueError('Path already compiled; use an explicit profile/provenance key')
        units={e['unit'] for p in ledger for e in p['evidence'] if self.ev.units[e['unit']]['type']=='intersection' and (self.visit_policy=='legacy' or e['status']!='rejected')}
        default=compress([Fact(False,True,positive=p['osrm_m']>1e-8) if p['state'] in UNKNOWN else None for p in ledger],self.episode_type)
        summaries={uid:compress([self.fact(p,self.ev.units[uid]) for p in ledger],self.episode_type) for uid in units}
        self.paths[key]=(default,summaries);self.pieces+=len(ledger)
        self.boundary_facts+=sum(len(s.whole) if s.whole is not None else len(s.head)+len(s.tail) for s in [default,*summaries.values()])
    def evaluate(self,keys):
        paths=[self.paths[k] for k in keys];units=set().union(*(s.keys() for _,s in paths));visits=[]
        for uid in sorted(units):
            state=self.episode_type(origin=True);events=[]
            for default,summaries in paths:
                summary=summaries.get(uid,default)
                if summary.whole is not None:state.feed(summary.whole);continue
                state.feed(summary.head);event=state.finish()
                if event:events.append(event)
                events.extend(summary.interior)
                state=self.episode_type();state.feed(summary.tail)
            event=state.finish(destination=True)
            if event:events.append(event)
            for number,event in enumerate(events,1):visits.append(dict(event,unit=uid,episode=number,reentry=number>1))
        return visits

def visit_counts(visits,exclude_origin=True):
    """Known and pending counts stay separate; no implicit nodal weighting."""
    from collections import Counter
    return dict(accepted=dict(Counter(v['unit'] for v in visits if v['accepted'] and not(exclude_origin and v['origin_inside']))),
                pending=dict(Counter(v['unit'] for v in visits if not v['accepted'])))
