"""Bind physical geometry to directed logistical OD without merging service identities."""
from collections import defaultdict
from .common import key

def logical_id(physical,u,v):return key({'physical_path':physical,'logical_OD':[u,v]})

def remap_attempts(cat,repairs):
    lookup={(r['logical_OD'][0],r['logical_OD'][1],r['source_path_id']):r for r in repairs}
    for i,attempt in enumerate(cat.get('attempts',[])):
        match=lookup.get((attempt.get('origin'),attempt.get('destination'),attempt.get('path_id')))
        if match:cat['attempts'][i]=dict(attempt,path_id=match['logical_path_id'],physical_path_id=match['physical_path_id'],source_acquisition_path_id=match['source_path_id'])

def validate_bindings(cat):
    for pair in cat['pairs']:
        u,v=pair['u'],pair['v']
        for pid in pair['paths']:
            p=cat['paths'][pid]
            if (p['origin'],p['destination'])!=(u,v):raise ValueError(f'Logical OD binding mismatch: {pid}: expected {(u,v)}, actual {(p["origin"],p["destination"])}')
            if p.get('stationary_transfer'):
                if any(p[k]!=0 for k in ('distance_m','duration_s','travel_cost_eur')) or p.get('unit_lengths_m') or p.get('ledger'):raise ValueError('Stationary service must retain zero physical displacement and no new historical contribution')
                if cat['snaps'][u]['location']!=cat['snaps'][v]['location']:raise ValueError('Stationary service endpoints are not identical')
    return True

def bind_logical_paths(cat):
    from .catalogue import physical_id,terminal
    repairs=[];physical={}
    for pair in cat['pairs']:
        u,v=pair['u'],pair['v'];bound=[]
        for pid in pair['paths']:
            p=cat['paths'][pid]
            if (p['origin'],p['destination'])!=(u,v):
                a,b=p['origin'],p['destination']
                if cat['snaps'][u]['location']!=cat['snaps'][a]['location'] or cat['snaps'][v]['location']!=cat['snaps'][b]['location']:raise ValueError('Cannot relabel a noncoincident physical path: '+pid)
                if pid not in physical:physical[pid]=physical_id(p['body'])
                phy=physical[pid];alias=logical_id(phy,u,v)
                if alias not in cat['paths']:
                    cat['paths'][alias]=dict(p,id=alias,origin=u,destination=v,physical_path_id=phy,logical_alias_of=pid)
                elif (cat['paths'][alias]['origin'],cat['paths'][alias]['destination'])!=(u,v):raise ValueError('Logical alias collision')
                repairs.append({'source_path_id':pid,'logical_path_id':alias,'physical_path_id':phy,'source_OD':[a,b],'logical_OD':[u,v],'rule':'identical_frozen_profile_locations; unchanged physical body and coefficients'})
                pid=alias
            if pid not in bound:bound.append(pid)
        pair['paths']=bound
    # Transfer only existing physical turn evidence for exactly identical profile locations and terminal keys.
    groups=defaultdict(lambda:{'in':set(),'out':set()})
    for p in cat['paths'].values():
        if p.get('stationary_transfer'):continue
        groups[p['destination']]['in'].add(terminal(p,True));groups[p['origin']]['out'].add(terminal(p,False))
    transfers=[];transition=cat['transitions']
    for stop,g in groups.items():
        if stop==0:continue
        same=[j for j in groups if j!=stop and cat['snaps'][j]['location']==cat['snaps'][stop]['location']]
        if not same:continue
        for tin in g['in']:
            for tout in g['out']:
                target=key([stop,tin,tout])
                if target in transition:continue
                sources=[(j,transition[key([j,tin,tout])]) for j in same if key([j,tin,tout]) in transition]
                if not sources or len({bool(r['valid']) for j,r in sources})!=1:continue
                j,proof=min(sources,key=lambda item:item[0]);transition[target]=dict(proof,coincident_service_witness={'source_stop':j,'target_stop':stop,'location':cat['snaps'][stop]['location'],'same_directed_terminal_keys':True})
                transfers.append({'source_stop':j,'target_stop':stop,'incoming_terminal':tin,'outgoing_terminal':tout,'valid':proof['valid']})
    remap_attempts(cat,repairs)
    validate_bindings(cat)
    report={'complete':True,'repairs':repairs,'turn_witness_transfers':transfers,'no_network_requests':True,'physical_coefficients_changed':False}
    if repairs:cat['logical_binding_recovery']=report
    return report
