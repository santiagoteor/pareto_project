"""Researcher-authorized point8: weights on existing candidates, no new geometry."""
from collections import Counter,defaultdict
from fractions import Fraction

GROUPS=('all','motorised','cycling','pedestrian','unclassifiable')

def cascade(event,units):
    year=int(event['year']);key=f"{year}|{event['expediente']}"
    if event['event_id']!=key:raise ValueError('Accident identity mismatch')
    loc=event['spatial_assignment'];state=loc['state'];candidates=sorted(set(loc['candidates']))
    if not isinstance(loc['level_conflict'],bool):raise ValueError('Explicit level-conflict classification required')
    if any(u not in units for u in candidates):raise ValueError('Unknown candidate unit')
    if state in ('outside','unassignable'):
        return dict(event_id=key,year=year,rule='excluded_'+state,weights={})
    if loc['unit'] is not None:
        uid=loc['unit']
        if state not in ('corridor','intersection') or units[uid]['type']!=state or loc['level_conflict']:raise ValueError('Inconsistent original confirmed assignment')
        return dict(event_id=key,year=year,rule='original_confirmed',weights={uid:Fraction(1)})
    if state not in ('uncertain','uncertain_node'):raise ValueError('Unsupported original state')
    if loc['level_conflict']:return dict(event_id=key,year=year,rule='excluded_level_conflict',weights={})
    if not candidates:raise ValueError('Uncertain event without candidates; do not silently create an assignment')
    if len(candidates)==1:chosen=candidates;rule='cascade_single'
    else:
        junctions=[u for u in candidates if units[u]['type']=='intersection']
        chosen=junctions or candidates;rule='cascade_intersection_priority' if junctions else 'cascade_uniform_corridors'
        if not junctions and any(units[u]['type']!='corridor' for u in chosen):raise ValueError('Unknown unit type')
    return dict(event_id=key,year=year,rule=rule,weights={u:Fraction(1,len(chosen)) for u in chosen})

def weighted_inventory(events,units):
    seen=set();allocations=[];counts=defaultdict(Fraction);groups=Counter();assigned=Counter();excluded=Counter();rules=Counter()
    for event in events:
        r=cascade(event,units);key=r['event_id']
        if key in seen:raise ValueError('Duplicate accident identity')
        seen.add(key);allocations.append(r);rules[r['rule']]+=1
        flags=event['participation'];member=['all',*[g for g in GROUPS[1:4] if flags[g]]]
        if not any(flags[g] for g in GROUPS[1:4]):member.append('unclassifiable')
        mass=sum(r['weights'].values(),Fraction())
        if mass not in (0,1):raise AssertionError('Event weights do not conserve identity')
        for g in member:
            groups[g]+=1;(assigned if mass else excluded)[g]+=1
            for uid,w in r['weights'].items():counts[uid,r['year'],g]+=w
    totals={g:sum((v for (u,y,group),v in counts.items() if group==g),Fraction()) for g in GROUPS}
    assert all(totals[g]==assigned[g] and assigned[g]+excluded[g]==groups[g] for g in GROUPS)
    return allocations,counts,dict(events=len(seen),rules=dict(rules),groups=dict(groups),assigned=dict(assigned),excluded=dict(excluded),
        exact_conservation=True,group_overlap='Allowed; never sum modal groups to infer distinct accidents',target='Fractional assigned-event mass; not injuries, exposure, physical certainty or accident probability')
