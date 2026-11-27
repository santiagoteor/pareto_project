"""Evidence-based installation/context links. Never equates modal exposure."""
import json,math,shutil
from collections import Counter,defaultdict
from pathlib import Path
import networkx as nx
from shapely.geometry import Point,LineString,shape
from shapely.ops import transform,unary_union
from shapely.strtree import STRtree
from support import M,street,signature,ROAD,read,write
from isolation import sha

def parallel_metrics(installation,axis):
    """Direction-independent context geometry; travel direction stays original."""
    if installation.length<=1e-6 or axis.length<=1e-6:return None
    a=Point(installation.coords[0]);b=Point(installation.coords[-1]);delta=(b.x-a.x,b.y-a.y)
    midpoint=installation.interpolate(.5,normalized=True);at=axis.project(midpoint);eps=min(5,axis.length/4)
    pa,pb=axis.interpolate(max(0,at-eps)),axis.interpolate(min(axis.length,at+eps))
    vector=(pb.x-pa.x,pb.y-pa.y);den=math.hypot(*delta)*math.hypot(*vector)
    if den<=1e-8:return None
    return dict(absolute_cosine=abs(sum(a*b for a,b in zip(delta,vector))/den),
                maximum_vertex_distance_m=max(Point(xy).distance(axis) for xy in installation.coords))

class ParallelProofs:
    def __init__(self,segments,units,axes):
        self.segments=segments;self.units=units;self.axes=axes;self.sl=list(segments.values())
        self.tree=STRtree([s['geom'] for s in self.sl]);self.coords={};self.cache={}
        for s in self.sl:self.coords.update(zip(s['nodes'],s['geom'].coords))

    def corridor_graph(self,unit):
        if unit['id'] in self.cache:return self.cache[unit['id']]
        js=[self.units[k] for k in unit['end_intersections']]
        if len(js)!=2:self.cache[unit['id']]=None;return None
        junction=unary_union([j['geom'] for j in js]);envelope=unary_union([unit['geom'],junction]).buffer(.25)
        reference={tuple(sorted((a,b))) for a,b in zip(unit['nodes'],unit['nodes'][1:])}
        graph=nx.Graph()
        for ix in self.tree.query(envelope):
            s=self.sl[int(ix)];t=s['tags']
            if t.get('area')=='yes' or signature(t)!=tuple(unit['signature']):continue
            same_name=street(t.get('name'))==unit['name_key']
            crossing=t.get('footway')=='crossing' or t.get('cycleway')=='crossing' or t.get('crossing') is not None
            for a,b in zip(s['nodes'],s['nodes'][1:]):
                edge=LineString([self.coords[a],self.coords[b]])
                if not envelope.covers(edge):continue
                in_gate=junction.buffer(.25).covers(edge)
                # Exclude the reference chain as a shortcut proving both doors.
                if tuple(sorted((a,b))) in reference and not in_gate:continue
                if not same_name and not (in_gate and (crossing or t.get('highway') in ROAD)):continue
                graph.add_edge(a,b)
        component={n:i for i,c in enumerate(nx.connected_components(graph)) for n in c}
        answer=dict(component=component,envelope=envelope,doors=[j['nodes'] for j in js],graph=graph)
        self.cache[unit['id']]=answer;return answer

    def prove(self,segment,unit):
        t=segment['tags'];kind='sidewalk' if t.get('footway')=='sidewalk' else 'cycleway' if t.get('highway')=='cycleway' else 'parallel_carriageway' if t.get('highway') in ROAD else None
        if kind is None or t.get('area')=='yes':return None,'unsupported_installation_semantics'
        if signature(t)!=tuple(unit['signature']):return None,'different_literal_level_signature'
        if not t.get('name') or street(t['name'])!=unit['name_key']:return None,'missing_or_different_street_name'
        metrics=parallel_metrics(segment['geom'],self.axes[unit['id']])
        if metrics is None or metrics['absolute_cosine']<.95 or metrics['maximum_vertex_distance_m']>18.25:return None,'not_parallel_within_existing_corridor_width'
        topology=self.corridor_graph(unit)
        if topology is None:return None,'not_two_explicit_topological_doors'
        if not topology['envelope'].covers(segment['geom']):return None,'installation_extends_beyond_corridor_and_doors'
        components={topology['component'].get(n) for n in segment['nodes']}
        if None in components or len(components)!=1:return None,'installation_not_in_one_verified_component'
        component=next(iter(components));witness=[]
        for door in topology['doors']:
            nodes=sorted(n for n in door if topology['component'].get(n)==component)
            if not nodes:return None,'no_nonreference_osm_path_to_both_doors'
            witness.append(nodes)
        paths=[nx.shortest_path(topology['graph'],segment['nodes'][0],door[0]) for door in witness]
        return dict(rule='same_named_parallel_installation_with_two_osm_doors',installation_type=kind,
            source_way=segment['way'],source_nodes=segment['nodes'],corridor=unit['id'],door_witness_nodes=witness,
            door_osm_paths=paths,topology_interpretation='undirected context proof only; not permission to transfer between installations',
            literal_signature=list(signature(t)),geometry=metrics,geometry_tolerance_m=.25,
            maximum_context_distance_m=18.25,minimum_absolute_cosine=.95,
            exposure_equivalence=False,interpretation='historical corridor context only; original modal access and direction retained'),None

def classify_piece(piece,segments,relations,evaluator,mode):
    """Exclusive primary cause; every unconfirmed metre enters exactly one bin."""
    if piece['state']=='accepted':return 'confirmed'
    if piece['state']=='zero_distance':return 'zero_distance'
    if piece['state']=='unmatched_physical':
        choices={s['id'] for s in evaluator.edges.get((piece['u'],piece['v']),[])}
        return 'osm_lineage_multiple' if len(choices)>1 else 'osm_lineage_missing'
    if piece['state']=='uncertain_geometry':return 'partial_geometry_or_annotation_length'
    s=segments.get(piece.get('segment'));t=s['tags'] if s else {}
    statuses={relations.get((piece.get('segment'),e['unit']),e['status']) for e in piece['evidence'] if e['status']!='rejected'}
    if t.get('area')=='yes':return 'area_boundary_not_street_axis'
    if 'pending_signature' in statuses:return 'literal_level_signature_conflict'
    if not statuses and any(t.get(k) not in (None,'no','0') for k in ('layer','level','bridge','tunnel')):return 'level_without_u2_support'
    if t.get('footway')=='crossing':return 'pedestrian_crossing_unresolved'
    if t.get('highway')=='cycleway' and 'pending_installation' in statuses:return 'parallel_cycleway'
    if t.get('footway')=='sidewalk':return 'parallel_sidewalk'
    if 'pending_junction' in statuses and statuses<={'pending_junction','lineage','context_accepted'}:return 'junction_membership_or_overlapping_gates'
    if t.get('highway')=='cycleway' and t.get('cycleway')=='crossing':return 'cycle_crossing_unresolved'
    if len(piece['evidence'])>1 and any(e['status'] in ('lineage','context_accepted') for e in piece['evidence']):return 'overlap_or_segmentation_competition'
    if piece['state'] in ('outside','rejected'):return 'no_compatible_reference_corridor'
    return 'installation_without_sufficient_semantics'

def diagnose(ledgers,segments,relations,evaluator):
    modes={m:Counter() for m in ('driving','cycling','walking')};detail=[]
    for rid,ledger in ledgers.items():
        mode=rid.split('-')[0]
        for i,p in enumerate(ledger):
            cause=classify_piece(p,segments,relations,evaluator,mode);modes[mode][cause]+=p['osrm_m']
            if cause!='confirmed':detail.append(dict(route=rid,piece=i,interval=p['interval'],metres=p['osrm_m'],cause=cause,
                segment=p.get('segment'),u=p['u'],v=p['v'],candidate_units=[e['unit'] for e in p['evidence']],
                source_tags=segments.get(p.get('segment'),{}).get('tags',{})))
    return {m:dict(c) for m,c in modes.items()},detail

def direction_diagnosis(ledgers,segments):
    checks={m:dict(contradiction_m=0.,explicit_access_prohibition_m=0.) for m in ('driving','cycling','walking')};details=[]
    for rid,rows in ledgers.items():
        mode=rid.split('-')[0]
        for p in rows:
            s=segments.get(p.get('segment'))
            if not s or p['osrm_m']<=1e-8:continue
            forward=(p['u'],p['v']) in set(zip(s['nodes'],s['nodes'][1:]))
            prohibited_direction=forward not in s.get('modal_directions',{}).get(mode,[True,False])
            prohibited_access=s.get('modal_access',{}).get(mode)=='no_explicit'
            checks[mode]['contradiction_m']+=p['osrm_m']*prohibited_direction
            checks[mode]['explicit_access_prohibition_m']+=p['osrm_m']*prohibited_access
            if prohibited_direction or prohibited_access:details.append(dict(route=rid,segment=s['id'],metres=p['osrm_m'],direction_contradiction=prohibited_direction,explicit_access_prohibition=prohibited_access))
    return dict(by_mode=checks,details=details,interpretation='tag/profile discrepancies are audits, not new permissions; original installation access remains unchanged')

def nodal_diagnosis(evaluations,ledgers,segments,evaluator):
    counts=defaultdict(Counter);detail=[]
    for row in evaluations:
        mode=row['route'].split('-')[0];pieces=ledgers[row['route']]
        ordinal=Counter();episode_cache={}
        for v in row['visits']:
            uid=v['unit'];index=ordinal[uid];ordinal[uid]+=1
            if v['accepted']:counts[mode]['confirmed']+=1;continue
            if 'start_piece' in v:a,b=v['start_piece'],v['end_piece']
            else:
                if uid not in episode_cache:
                    tokens=['inside' if any(e['unit']==uid for e in p['evidence']) else 'unknown' if p['state'] in ('unmatched_physical','uncertain_geometry') else 'outside' for p in pieces]
                    episode_cache[uid]=evaluator.rules.episodes(tokens)
                episode=episode_cache[uid][index];a,b=episode['start'],episode['end']
            sub=pieces[a:b];unit=evaluator.units[uid]
            if v.get('pending_reason')=='unmatched_geometry_gap':reason='osm_or_partial_geometry_gap'
            elif v.get('pending_reason')=='origin_destination_membership_uncertain':reason='origin_or_destination_uncertain'
            elif any(p.get('source_area') for p in sub):reason='area_contour_without_ordered_gate_passage'
            elif any(tuple(segments.get(p.get('segment'),{}).get('tags',{}).get(k) for k in ('layer','level','bridge','tunnel'))!=tuple(unit['signature']) for p in sub):reason='level_signature_not_resolved'
            else:reason='no_ordered_osm_entry_exit_at_modelled_gate'
            counts[mode][reason]+=1;detail.append(dict(route=row['route'],unit=v['unit'],reason=reason,episode=v))
    return {m:dict(c) for m,c in counts.items()},detail

def execute_correspondence(root,cfg,run,external):
    from spatial import HistoricalEvaluator
    from workflow import compare
    source=(root/cfg['correspondence_source']).resolve();history=Path(cfg['history_root'])
    for name,h in read(source/'SUCCESS.json')['outputs'].items():assert sha(source/name)==h
    for path,h in read(source/'inputs_sha256.json').items():assert sha(path)==h
    support=run/'support';support.mkdir(exist_ok=True)
    for name in ('segments.geojson','units.geojson','axes.geojson','relations.json','indicators.json'):
        shutil.copy2(source/'support'/name,support/name)
    segments={f['properties']['id']:dict(**f['properties'],geom=transform(M,shape(f['geometry']))) for f in read(support/'segments.geojson')['features']}
    units={f['properties']['id']:dict(**f['properties'],geom=transform(M,shape(f['geometry']))) for f in read(support/'units.geojson')['features']}
    axes={f['properties']['unit']:transform(M,shape(f['geometry'])) for f in read(support/'axes.geojson')['features']}
    old_evaluator=HistoricalEvaluator(source/'support',history);old_ledgers=read(source/'route_ledgers.json')
    relation_rows=read(support/'relations.json');old_relations={(r['segment'],r['unit']):r['status'] for r in relation_rows}
    before,before_detail=diagnose(old_ledgers,segments,old_relations,old_evaluator)
    write(run/'diagnosis_before.json',dict(metres_by_mode_and_exclusive_cause=before,interpretation='summed traversed metres over ten probes per mode; repeated traversal retained; not unique street kilometres'))
    write(run/'unconfirmed_intervals_before.json',before_detail)
    write(run/'direction_access_diagnosis.json',direction_diagnosis(old_ledgers,segments))
    proof_engine=ParallelProofs(segments,units,axes);proofs=[];failures=Counter();attempts=[]
    for relation in relation_rows:
        if relation['status']!='pending_installation' or units[relation['unit']]['type']!='corridor':continue
        proof,reason=proof_engine.prove(segments[relation['segment']],units[relation['unit']])
        if proof:
            relation['status']='context_accepted';relation['evidence_rule']=proof['rule'];relation['exposure_equivalence']=False
            proofs.append(dict(segment=relation['segment'],unit=relation['unit'],proof=proof))
        else:failures[reason]+=1
        attempts.append(dict(segment=relation['segment'],unit=relation['unit'],accepted=proof is not None,reason=reason))
    write(support/'relations.json',relation_rows);write(support/'visit_rules.json',dict(ordered_gate_passages=True,
        rule='confirm internal candidate episode only by consecutive ordered incoming/outgoing OSM edges at an original gate, compatible literal signatures, no unmatched gap; preserve all prior confirmations'))
    write(run/'parallel_link_proofs.json',proofs);write(run/'parallel_link_attempts.json',attempts)
    write(run/'parallel_link_summary.json',dict(accepted=len(proofs),accepted_by_type=dict(Counter(p['proof']['installation_type'] for p in proofs)),unresolved_reasons=dict(failures),
        stricter_cosine_098_relations=sum(p['proof']['geometry']['absolute_cosine']>=.98 for p in proofs),
        maximum_distance_18m_relations=sum(p['proof']['geometry']['maximum_vertex_distance_m']<=18 for p in proofs),
        exposures_equal=False,scope_unchanged=True,units_and_indicators_unchanged=True))
    evaluator=HistoricalEvaluator(support,history);new_ledgers={};rows=[];sensitivities=[];old_conf_m=new_conf_m=0.;regressions=[];old_nodal=[];new_nodal=[]
    combos=sorted({(r['scenario'],r['period']) for r in evaluator.indicators})
    for old in read(source/'route_tests.json'):
        rid=old['route'];body=read(source/'raw'/(rid+'.json'));ledger=evaluator.geometry_ledger(body,rid);new_ledgers[rid]=ledger
        previous=old_ledgers[rid];assert len(previous)==len(ledger),'No geometry/segmentation changes allowed'
        for a,b in zip(previous,ledger):
            for k in ('interval','u','v','segment','edge_start_m','edge_end_m','osrm_m'):assert a.get(k)==b.get(k)
            if a['state']=='accepted':
                old_conf_m+=a['osrm_m']
                if b['state']!='accepted' or b['unit']!=a['unit']:regressions.append(dict(route=rid,old=a,new=b))
                else:new_conf_m+=b['osrm_m']
        evaluations=[dict(route=rid,**evaluator.evaluate_solution([ledger],s,p)) for s,p in combos];sensitivities+=evaluations
        h=next(e for e in evaluations if e['scenario']=='reference' and e['period']=='2024-2025');new_nodal.append(h)
        legacy=dict(route=rid,**old_evaluator.evaluate_solution([previous],'reference','2024-2025'));old_nodal.append(legacy)
        # Every old confirmed visit must remain confirmed in its same candidate episode.
        for a,b in zip(legacy['visits'],h['visits']):
            assert a['unit']==b['unit'] and a['reentry']==b['reentry']
            if a['accepted']:assert b['accepted'] and a['type']==b['type']
        assert len(legacy['visits'])==len(h['visits'])
        total=sum(p['osrm_m'] for p in ledger);assert abs(total-old['annotation_m'])<1e-5
        confirmed=h['lengths_m'].get('corridor',0)+h['lengths_m'].get('intersection',0)
        linear=sum(p['osrm_m'] for p in ledger if p['state']=='accepted' and evaluator.units[p['unit']]['type']=='corridor' and evaluator.units[p['unit']]['denominator_valid'])
        row={**old}
        row.update(confirmed_u2_fraction=confirmed/total,evaluable_support_fraction=(linear+h['lengths_m'].get('intersection',0))/total,
            linear_valid_m=linear,nodal_confirmed_m=h['lengths_m'].get('intersection',0),unscored_m=total-linear-h['lengths_m'].get('intersection',0),
            lengths_m=h['lengths_m'],accepted_visits=h['accepted_visits'],pending_visits=h['pending_visits'],historical=h,
            linear_partial_lower=h['historical_linear_partial_lower'],linear_partial_upper=h['historical_linear_partial_upper'])
        rows.append(row)
    assert not regressions
    write(run/'route_tests.json',rows);write(run/'route_ledgers.json',new_ledgers);write(run/'sensitivity.json',sensitivities)
    new_relations={(r['segment'],r['unit']):r['status'] for r in relation_rows}
    after,after_detail=diagnose(new_ledgers,segments,new_relations,evaluator)
    write(run/'diagnosis_after.json',dict(metres_by_mode_and_exclusive_cause=after));write(run/'unconfirmed_intervals_after.json',after_detail)
    nodal_before,_=nodal_diagnosis(old_nodal,old_ledgers,segments,old_evaluator)
    nodal_after,nodal_detail=nodal_diagnosis(new_nodal,new_ledgers,segments,evaluator)
    write(run/'nodal_diagnosis.json',dict(before=nodal_before,after=nodal_after,counts_are='candidate episodes, never vertices or geometry fragments'))
    write(run/'pending_visits.json',nodal_detail)
    # Node witnesses/costs cannot cure missing exposure or an unapproved objective.
    complete=all(r['unscored_m']<=1e-6 and r['pending_visits']==0 for r in rows)
    readiness=dict(generate_new_logistics=complete,rule='complete spatial accounting and no unresolved visits on validation probes; no arbitrary coverage percentage',
        reason='unscored traversals or pending nodal episodes remain' if not complete else 'structural probe completeness passed; objective approval still required')
    write(run/'logistics_readiness.json',readiness)
    complete_solutions=reevaluate_existing_solutions(root,run,cfg,evaluator)
    write(run/'dominance_readiness.json',dict(approved_second_objective=False,frontier_declared=False,
        status='blocked_pending_second_objective_and_complete_or_approved_uncertainty_model',
        candidate_components=['operating_cost_eur','historical_linear_context','historical_node_counts_and_visits'],
        rule='no implicit scalar sum; partial scores cannot certify dominance; src/dominance.py requires explicit scientific approval and comparable complete intervals'))
    stats=[]
    for mode in ('driving','cycling','walking'):
        group=[r for r in rows if r['mode']==mode];old=[r for r in read(source/'route_tests.json') if r['mode']==mode]
        total=sum(r['annotation_m'] for r in group);confirmed=sum(r['annotation_m']*r['confirmed_u2_fraction'] for r in group)
        stats.append(dict(mode=mode,total_traversed_m=total,unconfirmed_before_m=sum(before[mode].values())-before[mode].get('confirmed',0),
            unconfirmed_after_m=sum(after[mode].values())-after[mode].get('confirmed',0),
            coverage_min=min(r['confirmed_u2_fraction'] for r in group),coverage_max=max(r['confirmed_u2_fraction'] for r in group),
            coverage_weighted=confirmed/total,accepted_visits=sum(r['accepted_visits'] for r in group),pending_visits=sum(r['pending_visits'] for r in group)))
    write(run/'coverage_by_mode.json',stats)
    validation=dict(status='complete_correspondence_refinement_with_explicit_uncertainty',accepted_parallel_relations=len(proofs),
        old_confirmed_metres=old_conf_m,preserved_old_confirmed_metres=new_conf_m,regressions=regressions,
        route_tests=len(rows),new_osrm_queries=0,full_solutions_reevaluated=len(complete_solutions),new_logistic_generation_authorized_by_completeness=complete,
        units_unchanged=sha(support/'units.geojson')==sha(source/'support/units.geojson'),indicators_unchanged=sha(support/'indicators.json')==sha(source/'support/indicators.json'))
    correspondence_report(run,stats,proofs,failures,before,after,nodal_after,complete_solutions,readiness)
    inputs=dict(read(source/'inputs_sha256.json'))
    for name,h in read(source/'SUCCESS.json')['outputs'].items():inputs[str(source/name)]=h
    logistic_source=root/'outputs/sant-antoni-ecopol-origin'
    for name,h in read(logistic_source/'SUCCESS.json')['outputs'].items():assert sha(logistic_source/name)==h;inputs[str(logistic_source/name)]=h
    write(run/'inputs_sha256.json',inputs)
    return validation

def reevaluate_existing_solutions(root,run,cfg,evaluator):
    """Complete archived delivery tasks, explicitly not new route probes/plans."""
    import os,sys
    from logistics import validate_routes
    glims=Path(os.environ[cfg['glims_root_env']]);sys.path.insert(0,str(glims))
    from glims.common.cost_utils import load_cost_parameters,calculate_direct_route_operating_cost
    from glims.common import constants
    source=root/'outputs/sant-antoni-ecopol-origin';instance=read(source/'baseline/instance.json')
    demand=[float(c['Demand']) for c in instance['clients']];costs=load_cost_parameters(glims/'data/cost_parameters.csv')
    output=[];ledgers_by_solution={};all_sensitivity=[]
    combos=sorted({(r['scenario'],r['period']) for r in evaluator.indicators})
    for s in read(source/'solutions.json'):
        detail=read(source/'baseline'/(s['id']+'.json'));plan=detail['plan'];validate_routes(plan['routes'],demand,s['capacity_packages'])
        ledgers=[]
        for i,r in enumerate(detail['routes']):
            body=read(source/'baseline'/r['raw_file']);ledger=evaluator.geometry_ledger(body,f"{s['id']}:{i+1}");ledgers.append(ledger)
            assert r['total_min']<=constants.MAX_ROUTE_DURATION_MIN+1e-6
        mode_cfg=cfg['modes'][s['mode']];prefix=mode_cfg['cost_prefix']
        _,_,cost=calculate_direct_route_operating_cost(distance_km=s['distance_km'],total_duration_min=s['total_duration_min'],
            route_count=s['tours'],route_start_time_per_route_min=s['preparation_min'],cost_per_km=costs[prefix+'_cost_per_km'],labor_cost_per_hour=costs[prefix+'_labor_cost_per_hour'])
        assert abs(cost-s['cost_eur'])<1e-8,'Frozen solution cost changed'
        evaluations=[dict(solution=s['id'],**evaluator.evaluate_solution(ledgers,a,b)) for a,b in combos];all_sensitivity+=evaluations
        h=next(e for e in evaluations if e['scenario']=='reference' and e['period']=='2024-2025');total=sum(p['osrm_m'] for ll in ledgers for p in ll)
        output.append(dict(id=s['id'],mode=s['mode'],algorithm=s['algorithm'],plan_fingerprint=__import__('hashlib').sha256(json.dumps(plan['routes']).encode()).hexdigest(),
            packages=sum(demand),customers=len(demand),tours=s['tours'],distance_km=s['distance_km'],total_duration_min=s['total_duration_min'],cost_eur=cost,
            cost_function='GLIMS.calculate_direct_route_operating_cost',cost_boundary=s['economic_boundary'],
            provenance='reevaluation of frozen complete Ecopol CWS/ILS solutions, not newly generated plans or OD probes',
            archived_detail=str(source/'baseline'/(s['id']+'.json')),historical=h,
            spatial_coverage_fraction=(h['lengths_m'].get('corridor',0)+h['lengths_m'].get('intersection',0))/total,
            full_historical_score=None))
        ledgers_by_solution[s['id']]=ledgers
    write(run/'solutions.json',output);write(run/'solution_ledgers.json',ledgers_by_solution);write(run/'solution_sensitivity.json',all_sensitivity)
    return output

def correspondence_report(run,stats,proofs,failures,before,after,nodal,solutions,readiness):
    import html
    from figures import Figure
    figs=run/'figures';figs.mkdir(exist_ok=True)
    fig=Figure(1220,540,'Installation-to-corridor context: conservative refinement')
    fig.text(30,85,'Same territory and archived paths; context association does NOT equate exposure',18)
    summary=['|Modalidad|Metros pendientes antes|Después|Cobertura confirmada nueva|Visitas confirmadas/pendientes|', '|---|---:|---:|---:|---:|']
    for i,s in enumerate(stats):
        y=170+i*110;fig.text(30,y,s['mode'],22);maximum=max(s['unconfirmed_before_m'],1)
        fig.rect(205,y-30,550,16,'#bcbcbc');fig.rect(205,y-9,550*s['unconfirmed_after_m']/maximum,16,'#3264a8')
        fig.text(800,y,f"{s['unconfirmed_before_m']:.1f} -> {s['unconfirmed_after_m']:.1f} m",19)
        summary.append(f"|{s['mode']}|{s['unconfirmed_before_m']:.1f}|{s['unconfirmed_after_m']:.1f}|{s['coverage_min']:.1%}–{s['coverage_max']:.1%}|{s['accepted_visits']}/{s['pending_visits']}|")
    fig.text(30,510,'Pending metres are summed traversal distance across ten probes per mode, including repeated passages.',17);fig.save(figs,'pending_distance')
    causes=['|Causa exclusiva|Cycling antes/después (m)|Walking antes/después (m)|','|---|---:|---:|']
    names=sorted((set(before['cycling'])|set(before['walking'])|set(after['cycling'])|set(after['walking']))-{'confirmed','zero_distance'})
    for key in names:causes.append(f"|{key}|{before['cycling'].get(key,0):.1f}/{after['cycling'].get(key,0):.1f}|{before['walking'].get(key,0):.1f}/{after['walking'].get(key,0):.1f}|")
    log=['|Solución completa archivada|Tours|km|EUR ruta GLIMS|Cobertura nueva|Visitas pendientes|','|---|---:|---:|---:|---:|---:|']
    for s in solutions:log.append(f"|{s['id']}|{s['tours']}|{s['distance_km']:.3f}|{s['cost_eur']:.3f}|{s['spatial_coverage_fraction']:.1%}|{s['historical']['pending_visits']}|")
    headers=['mode','total_traversed_m','unconfirmed_before_m','unconfirmed_after_m','coverage_min','coverage_max','accepted_visits','pending_visits']
    table='<tr>'+''.join('<th>'+k+'</th>' for k in headers)+'</tr>'
    for s in stats:table+='<tr>'+''.join('<td>'+html.escape(str(s[k]))+'</td>' for k in headers)+'</tr>'
    (run/'tables.html').write_text('<meta charset="utf-8"><h1>Correspondencias U2: territorio fijo</h1><table border="1">'+table+'</table>',encoding='utf-8')
    text=f'''# Correspondencias multimodales: Sant Antoni–Ecopol

Territorio, segmentos, corredores, intersecciones e indicadores originales conservados. Se reproducen las30 rutas archivadas sin consultas OSRM nuevas, extracción PBF, ampliación ni auditoría general. Se confirma que ningún metro ni visita previamente confirmados pierde su confirmación. La distancia se conserva por fragmentos/pasadas, no por geometría unificada.

'''+ '\n'.join(summary)+'''

Los metros son suma de recorridos de diez pruebas por modalidad, con repeticiones; no longitud única de red ni exposición al tráfico. Las causas exclusivas no se suman con visitas nodales, cuya unidad es episodio. Dirección, sentidos, accesibilidad e identidad permanecen en cada instalación original; un enlace U2 no permite transferencias logísticas entre instalaciones.

'''+ '\n'.join(causes)+f'''

**Resoluciones espaciales:** {len(proofs)} relaciones instalación–corredor cuentan con prueba reproducible. Exigen categoría explícita (acera, carril bici o calzada paralela), mismo nombre de calle normalizado, misma firma literal de nivel, alineación absoluta>=0.95, distancia dentro de la banda U2 existente y conexión mediante nodos OSM a ambas puertas. El eje de referencia se excluye del grafo de prueba como atajo. Conectores de otras calles se permiten solo dentro de las puertas existentes y con evidencia de cruce o calzada. Tolerancia0.25m solo para precisión geométrica, no ampliación del territorio. No se decide por accidentes ni por cobertura. parallel_link_proofs.json conserva caminos de nodos hacia ambas puertas y reglas; parallel_link_attempts.json conserva rechazos. Los contornos de áreas no se aceptan como ejes ni conectores. Niveles desconocidos se mantienen literales; no se homologan con0.

**Exposición:** context_accepted significa pertenencia al contexto histórico del corredor, no equivalencia entre acera, carril bici y calzada. No existen denominadores modales ni una calibración de riesgo individual; no se traslada un riesgo de calzada a una bicicleta o peatón. La densidad continúa siendo una carga histórica territorial condicionada. Las capas físicas mantienen etiquetas y accesos, y los eventos no se reasignan ni duplican. Intersecciones próximas y unidades competidoras no se fusionan por conveniencia.

**Visitas:** además de conservar confirmaciones anteriores, un episodio interno puede confirmarse mediante pares ordenados de aristas que entran y salen del mismo nodo OSM original, con firma compatible y sin hueco desconocido. Un buffer por sí solo no confirma visita. Se cuentan episodios continuos, no nodos ni fragmentos; retorno por el mismo brazo y reentrada permanecen diferenciados. Origen/destino inciertos, contornos, niveles y falta de pares verificables siguen pendientes. nodal_diagnosis.json/pending_visits.json conservan causas y testigos.

## Soluciones completas y condición de avance

'''+ '\n'.join(log)+f'''

Estas seis evaluaciones son soluciones completas CWS/ILS previamente generadas desde Ecopol, no los30 caminos de prueba ni seis planes nuevos distintos: bicicleta/peatón pueden repetir el mismo plan entre heurísticas. Se verifican ocho clientes/61 paquetes una vez, cargas y duración; se recalculan los costes con la función y catálogo GLIMS y se exige igualdad1e-8. No se añade fee, comisión ni coste nuevo. Capacidad y disponibilidad reales de Ecopol siguen desconocidas. solution_sensitivity.json contiene162 evaluaciones; solution_ledgers.json conserva sus recorridos y fuente. Las componentes históricas lineal y nodal siguen separadas y el score completo es null.

No se genera una nueva familia logística mientras queden metros sin evaluar o episodios nodales pendientes en las pruebas. Esta condición de integridad no es un porcentaje de cobertura arbitrario: no asigna cero a lo desconocido. logistics_readiness.json: {readiness['reason']}. La generación adicional solicitada queda condicionada a resolver esos casos o aprobar científicamente cómo representar su incertidumbre; no se presentan planes archivados como un experimento nuevo.

## Dominancia y decisión sobre Pareto

src/dominance.py prepara dominancia intervalar genérica, probada con ejemplos sintéticos. Exige definición del segundo objetivo aprobada, misma demanda/origen/frontera económica/periodo y puntuaciones completas o cotas completas justificadas. Rechaza puntuaciones parciales o desconocidas; no combina lineal/nodal ni declara frontera. dominance_readiness.json registra el bloqueo en estos datos.

Para una optimización defendible faltan: resolver asociaciones y visitas remanentes (incluidos cruces, contornos y soporte de nivel), validar operacionalmente instalaciones/restricciones, y aprobar qué representa el segundo objetivo y cómo trata incertidumbre y exposición modal. Más cobertura no sustituye esas validaciones. No se modifica GLIMS, hybrid-lastmile-sim, datos originales ni experimentos anteriores; manifiestos y estado externo antes/después verifican la ejecución.

Comando: run.py all --config config/correspondence.json con las variables de entorno del README.
'''
    (run/'RESULTADOS.md').write_text(text,encoding='utf-8')
