"""Independent physical replay certification; shared canonical implementation.

Historical frozen runtimes are never edited. No optimizer state is read here.
"""
from .combined_history import evaluate_combined

def validate_rows(rows,cat,instance,rule,rates,costfn,*,historical_evaluator=None):
    from collections import Counter
    from src.arc_routing.catalogue import continuation_valid,tour_continuations_valid
    max_cost=max_h=0.
    for row in rows:
        assert Counter(i for r in row['plan'] for i in r)==Counter(range(1,len(instance['clients'])+1))
        assert len(row['plan'])==len(row['tours']), 'Tour count differs from logistical plan'
        assert [list(t['order']) for t in row['tours']]==[list(r) for r in row['plan']], 'Tour orders differ from logistical plan'
        assert row['path_ids']==[pid for t in row['tours'] for pid in t['path_ids']], 'Flattened physical paths differ from tours'
        c=h=duration_total=distance=0.
        for tour in row['tours']:
            chain=[0,*tour['order'],0];paths=[cat['paths'][pid] for pid in tour['path_ids']]
            assert len(paths)==len(chain)-1, f'Path/transition count mismatch for tour {tour["order"]}: {len(paths)} vs {len(chain)-1}'
            for leg in range(len(chain)-1):
                p=paths[leg];u,v=chain[leg:leg+2]
                assert (p['origin'],p['destination'])==(u,v), f'OD mismatch in tour {tour["order"]}, leg {leg}, path {tour["path_ids"][leg]}: expected {(u,v)}, actual {(p["origin"],p["destination"])}'
            assert tour_continuations_valid(cat,tour['order'],tour['path_ids'])
            load=sum(float(instance['clients'][i-1]['Demand']) for i in tour['order']);assert load<=rule.capacity
            dur=rule.preparation_min+rule.service_min*len(tour['order'])+sum(p['duration_s'] for p in paths)/60
            assert dur<=rule.maximum_duration_min+1e-8
            km=sum(p['distance_m'] for p in paths)/1000
            _,_,money=costfn(distance_km=km,total_duration_min=dur,route_count=1,route_start_time_per_route_min=rule.preparation_min,cost_per_km=rule.cost_per_km,labor_cost_per_hour=rule.labor_per_hour)
            c+=money;h+=sum(l/1000*rates[u] for p in paths for u,l in p['unit_lengths_m'].items());duration_total+=dur;distance+=km*1000
        if historical_evaluator is not None:h=historical_evaluator(row)
        max_cost=max(max_cost,abs(c-row['objectives'][0]));max_h=max(max_h,abs(h-row['objectives'][1]))
        assert abs(duration_total-row['duration_min'])<1e-7 and abs(distance-row['distance_m'])<1e-6
    assert max_cost<1e-8 and max_h<1e-8
    return dict(validated_solutions=len(rows),cost_error=max_cost,historical_error=max_h,complete_deliveries=True,capacity_duration_continuity=True,physical_paths_preserved=True)

def certify(rows,cat,instance,rule,bundle,costfn,index,partition):
    rates=bundle.corridor_rates({u for p in cat['paths'].values() for u in p['unit_lengths_m']})
    def historical(row):
        used={pid for t in row['tours'] for pid in t['path_ids']}
        local_cat=dict(cat,paths={pid:cat['paths'][pid] for pid in used})
        local_partition=dict(partition,paths={pid:partition['paths'][pid] for pid in used})
        c=evaluate_combined(bundle,local_cat,[t['path_ids'] for t in row['tours']],visit_index=index,exclude_origin=False,partition=local_partition)
        if not c['historical_objective_complete']:raise ValueError('Incomplete historical objective cannot be certified')
        occurrences=[cat['paths'][pid] for tour in row['tours'] for pid in tour['path_ids']]
        approximate=[r for path in occurrences for r in path.get('approved_approximation_pieces',[])]
        if approximate:
            linear=[r for r in approximate if r['proof']['kind']=='corridor']
            node_units={u for r in approximate if r['proof']['kind']=='intersection' for u in (r['proof'].get('units') or [r['proof']['unit']])}
            row['spatial_approximation']=dict(approximated_corridor_m=sum(r['metres'] for r in linear),approximated_intersection_m=sum(r['metres'] for r in approximate if r['proof']['kind']=='intersection'),linear_approximate_H=sum(r['metres']/1000*bundle.payload['corridors'][r['unit']]['mean'] for r in linear),nodal_approximation_H_upper_bound=sum(n*bundle.payload['intersections'][u]['mean'] for u,n in c['accepted_visits'].items() if u in node_units),nodal_bound_definition='Visits to any physical unit touched by approximated membership; includes mixed direct/approximated episodes',physical_distance_added_m=0,physical_time_added_s=0,scope='Approved spatial approximation on actual archived modal paths; not direct geometric identity or door-to-door certification')
            row['historical_evaluation_scope']='Complete under explicitly approved bounded spatial approximation; direct and approximated contributions separate'
        row.update(historical_components=c,historical_evaluation_complete=True,
            historical_evaluation_scope=('Complete under approved spatial approximation; direct and approximated contributions separate' if approximate else 'Complete computation on delivered statistical support; not complete safety or individual probability'),
            historical_objective_is_partial=False,full_route_historical_index=c['combined_objective'],
            unknown_m=c['unsupported_m'],intersection_m=c['intersection_supported_m'],combined_spatial_coverage=c['combined_spatial_coverage'])
        return c['combined_objective']
    return validate_rows(rows,cat,instance,rule,rates,costfn,historical_evaluator=historical)

def annotate(row):
    row.update(historical_objective_kind='approved_combined_corridor_intersection',historical_units='assigned-event-equivalents/year',
        historical_linear=sum(t['historical_linear'] for t in row['tours']),historical_nodal=sum(t['historical_nodal'] for t in row['tours']))
    return row
