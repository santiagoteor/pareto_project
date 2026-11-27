"""Exploratory historical U2 analysis. No optimizer, HTTP, original-data mutation or scalar F2."""
import argparse
import csv
import hashlib
import importlib.metadata
import importlib.util
import json
import math
import os
import platform
import sys
from collections import Counter, defaultdict
from portable_runtime import Path

from pyproj import Transformer
from shapely.geometry import LineString, Point, mapping, shape
from shapely.ops import substring, transform, unary_union
from shapely.strtree import STRtree

M=Transformer.from_crs(4326,25831,always_xy=True).transform
W=Transformer.from_crs(25831,4326,always_xy=True).transform


def read(p):return json.loads(Path(p).read_text(encoding='utf-8'))
def write(p,v):Path(p).write_text(json.dumps(v,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def uid(prefix,v):return prefix+'-'+hashlib.sha256(json.dumps(v,sort_keys=True).encode()).hexdigest()[:16]
def signature(t):return tuple(t.get(k) for k in ('layer','level','bridge','tunnel'))


def street(n):
    import re,unicodedata
    n=''.join(c for c in unicodedata.normalize('NFKD',n or '').lower() if not unicodedata.combining(c))
    n=re.sub(r"^(carrer|avinguda|ronda|placa)\s+(del |de la |de les |dels |de |d')?",'',n)
    return re.sub('[^a-z0-9]','',n)


def count_envelopes(events,units,years):
    """Upper bounds are marginal candidate envelopes, never jointly additive."""
    known=Counter();possible=Counter()
    for e in events:
        if e['year'] not in years:continue
        if e['unit'] is not None:known[e['unit']]+=1
        elif e['state']!='outside':
            for k in set(e['candidates']):possible[k]+=1
    rows=[]
    for u in units:
        n=known[u['id']];q=possible[u['id']];L=u.get('reference_km')
        valid=u['type']=='corridor' and u['denominator_valid'] and L is not None and L>0
        den=L*len(years) if valid else None
        rows.append(dict(unit=u['id'],type=u['type'],name=u.get('name'),years=years,T_years=len(years),
            reference_km=u.get('reference_km'),denominator_valid=valid,
            resolved_events=n,uncertain_candidate_events=q,count_upper_envelope=n+q,
            density_lower=n/den if valid else None,density_upper_envelope=(n+q)/den if valid else None,
            density_point=n/den if valid and q==0 else None,
            density_units='registered accidents / reference km / year' if valid else None,
            interpretation='conditional registered-event proxy; no traffic exposure; upper bounds not jointly additive'))
    return rows


def membership_status(evidence):
    usable=[e for e in evidence if e['status']!='rejected']
    accepted=[e for e in usable if e['status'] in ('lineage','context_accepted')]
    if len(usable)==1 and len(accepted)==1:return 'accepted',accepted[0]['unit']
    if usable:return 'pending',None
    return ('rejected' if evidence else 'outside'),None


def partial_interval(lower,upper,accepted_support_m,candidate_support_m):
    if accepted_support_m+candidate_support_m<=1e-8:return None,None
    return lower,upper


def allocation(primary,near,eligible,level_conflict,boundary,node_policy='retain'):
    """No uniform allocation of unresolved events and no unknown-to-zero conversion."""
    candidates=sorted(set(near))
    if not candidates:return 'outside',None,candidates
    if not eligible:return 'unassignable',None,candidates
    if len(primary)!=1 or len(candidates)!=1 or level_conflict or boundary:return 'uncertain',None,candidates
    if node_policy=='uncertain' and primary[0]['type']=='intersection':return 'uncertain_node',None,candidates
    return primary[0]['type'],primary[0]['id'],candidates


ROAD={'primary','secondary','tertiary','residential','service','living_street','primary_link','secondary_link','tertiary_link','unclassified'}

def extend_support(reference,history,logistics,out,max_new):
    """Directed extension selected by unique archived logistics paths, never events."""
    import networkx as nx
    out.mkdir(exist_ok=True)
    raw=read(history/'e0-run-v1/segments.geojson')['features']
    ss={f['properties']['id']:dict(**f['properties'],geom=transform(M,shape(f['geometry']))) for f in raw}
    coords={};graphs=defaultdict(nx.Graph);names=defaultdict(set);edge_source={};edge_segments=defaultdict(list)
    for s in ss.values():
        coords.update(zip(s['nodes'],s['geom'].coords));t=s['tags'];sig=signature(t);name=street(t.get('name'))
        for a,b in zip(s['nodes'],s['nodes'][1:]):edge_segments[tuple(sorted((a,b)))].append(s)
        if t.get('area')=='yes' or t.get('highway') not in ROAD or not name:continue
        for a,b in zip(s['nodes'],s['nodes'][1:]):
            graphs[(name,sig)].add_edge(a,b);names[(a,sig)].add(name);names[(b,sig)].add(name)
            edge_source[(name,sig,tuple(sorted((a,b))))]=s['id']
    gates={k for k,v in names.items() if len(v)>=2}
    features=read(reference/'units.geojson')['features']
    units={f['properties']['id']:dict(**f['properties'],geom=transform(M,shape(f['geometry']))) for f in features}
    axes={f['properties']['unit']:transform(M,shape(f['geometry'])) for f in read(reference/'axes.geojson')['features']}
    existing_edges={tuple(sorted((a,b))) for u in units.values() if u['type']=='corridor' for a,b in zip(u['nodes'],u['nodes'][1:])}
    domain=transform(M,shape(read(history/'e0-run-v1/domain.geojson')['features'][1]['geometry']))
    candidates={};rejected=Counter();used_raw=set()
    # All unique tour geometries, common to both algorithms if identical. Repeated
    # traversals within each tour retain their contribution to selection metres.
    for solution in read(logistics/'solutions.json'):
        detail=read(logistics/(solution['id']+'.json'))
        for route in detail['routes']:
            name=route['raw_file']
            if name in used_raw:continue
            used_raw.add(name);body=read(logistics/name)
            for leg in body['routes'][0]['legs']:
                ann=leg['annotation'];ns=[str(n) for n in ann['nodes']]
                for a,b,metres in zip(ns,ns[1:],ann['distance']):
                    sources={s['id']:s for s in edge_segments.get(tuple(sorted((a,b))),[])}
                    if len(sources)!=1:rejected['multiple_or_missing_source_edge']+=1;continue
                    s=next(iter(sources.values()));t=s['tags'];sig=signature(t);n=street(t.get('name'));g=graphs.get((n,sig))
                    if g is None or not g.has_edge(a,b):rejected['not_named_road_axis']+=1;continue
                    def trace(cur,prev):
                        path=[cur]
                        while (cur,sig) not in gates and g.degree(cur)==2:
                            nxt=next(v for v in g.neighbors(cur) if v!=prev)
                            if nxt in path:return None
                            path.append(nxt);prev,cur=cur,nxt
                        return path
                    left,right=trace(a,b),trace(b,a)
                    if not left or not right:rejected['cycle']+=1;continue
                    path=list(reversed(left))+right
                    if any((n,sig) not in gates for n in (path[0],path[-1])):rejected['missing_two_named_gates']+=1;continue
                    path=min(tuple(path),tuple(reversed(path)));edges={tuple(sorted((u,v))) for u,v in zip(path,path[1:])}
                    if edges & existing_edges:rejected['existing_axis']+=1;continue
                    axis=LineString([coords[n] for n in path])
                    if not domain.covers(axis):rejected['axis_outside_original_domain']+=1;continue
                    key=(n,sig,path)
                    if key not in candidates:candidates[key]=dict(name=t['name'],name_key=n,signature=sig,nodes=list(path),
                        reference_segments=sorted({edge_source[(n,sig,e)] for e in edges}),score_m=0.)
                    candidates[key]['score_m']+=metres
    ranked=sorted(candidates.values(),key=lambda c:(-c['score_m'],c['name_key'],tuple(c['nodes'])))
    selected=[];occupied=set(existing_edges)
    for c in ranked:
        edges={tuple(sorted((a,b))) for a,b in zip(c['nodes'],c['nodes'][1:])}
        if edges & occupied:continue
        selected.append(c);occupied|=edges
        if len(selected)>=max_new:break
    for c in selected:
        sig=tuple(c['signature']);ends=[]
        for n in (c['nodes'][0],c['nodes'][-1]):
            k=uid('J',[sig,n]);ends.append(k)
            units.setdefault(k,dict(id=k,type='intersection',signature=sig,nodes=[n],historical_unit=None,
                denominator_valid=False,reference_km=None,geom=Point(coords[n]).buffer(10).intersection(domain)))
        k=uid('C',[sig,c['nodes']]);axes[k]=LineString([coords[n] for n in c['nodes']])
        units[k]=dict(id=k,type='corridor',name=c['name'],name_key=c['name_key'],signature=sig,nodes=c['nodes'],
            reference_segments=c['reference_segments'],end_intersections=ends,historical_unit=None,
            geom=axes[k].buffer(18,cap_style='flat').intersection(domain))
    for u in units.values():
        if u['type']!='corridor':continue
        u['geom']=u['geom'].difference(unary_union([j['geom'] for j in units.values() if j['type']=='intersection' and tuple(j['signature'])==tuple(u['signature'])]))
        L=axes[u['id']].intersection(u['geom']).length
        u.update(reference_km=L/1000,denominator_valid=L>1e-6 and all(ss[k]['tags'].get('area')!='yes' for k in u['reference_segments']))
    corridors=[u for u in units.values() if u['type']=='corridor']
    for i,u in enumerate(corridors):
        for v in corridors[i+1:]:
            if tuple(u['signature'])==tuple(v['signature']) and axes[u['id']].intersection(axes[v['id']]).length>1e-6:
                u['denominator_valid']=v['denominator_valid']=False
    prior={(r['segment'],r['unit']):r['status'] for r in read(reference/'relations.json')}
    units_list=list(units.values());tree=STRtree([u['geom'] for u in units_list]);relations=[]
    for s in ss.values():
        for ix in tree.query(s['geom']):
            u=units_list[int(ix)];overlap=s['geom'].intersection(u['geom']).length
            if overlap<=1e-8:continue
            status=prior.get((s['id'],u['id']))
            if status is None:
                if signature(s['tags'])!=tuple(u['signature']):status='pending_signature'
                elif u['type']=='intersection':status='lineage' if set(s['nodes'])&set(u['nodes']) else 'pending_junction'
                elif s['tags'].get('area')=='yes':status='pending_area'
                elif set(zip(s['nodes'],s['nodes'][1:])) & (set(zip(u['nodes'],u['nodes'][1:]))|set(zip(u['nodes'][1:],u['nodes']))):status='lineage'
                elif s['tags'].get('name') and street(s['tags']['name'])!=u['name_key']:status='rejected'
                else:status='pending_installation'
            relations.append(dict(segment=s['id'],unit=u['id'],way=s['way'],status=status,overlap_m=overlap,
                                  raw_signature=signature(s['tags']),source_area=s['tags'].get('area')=='yes'))
    write(out/'units.geojson',dict(type='FeatureCollection',features=[dict(type='Feature',properties={k:v for k,v in u.items() if k!='geom'},geometry=mapping(transform(W,u['geom']))) for u in units.values()]))
    write(out/'axes.geojson',dict(type='FeatureCollection',features=[dict(type='Feature',properties=dict(unit=k),geometry=mapping(transform(W,a))) for k,a in axes.items()]))
    write(out/'relations.json',relations)
    write(out/'selection.json',dict(rule='unique logistics geometries; descending road-axis metres, name and original OSM nodes; no event data; max additions fixed before results',
        maximum_additions=max_new,selected=selected,candidates=ranked,rejected=dict(rejected)))
    indicators,summaries,states=assign_events(units,axes,ss,history)
    write(out/'indicators.json',indicators);write(out/'event_states.json',states)
    write(out/'validation.json',dict(corridors=len(corridors),intersections=len(units)-len(corridors),added_corridors=len(selected),
        valid_denominators=sum(u['denominator_valid'] for u in corridors),event_conservation=summaries,
        area_reference_segments=sum(ss[s]['tags'].get('area')=='yes' for u in corridors for s in u['reference_segments']),
        pending_e04=sum(r['status']=='pending_e04' for r in relations)))
    return out

def assign_events(units,axes,segments,history,source=None):
    cfg=read(history/'reproducible-pilot-v1/config.json')
    if source is None:source=read(history/'e0-run-v1/assignments.json')
    ids=list(units);tree=STRtree([units[k]['geom'] for k in ids]);allrows=[];summaries=[];states={}
    for scenario in cfg['scenarios']:
        params={**cfg['assignment'],**scenario};b=params['boundary_m'];events=[]
        for a in source:
            p=Point(M(a['lon'],a['lat']));near=[ids[int(i)] for i in tree.query(p.buffer(b)) if units[ids[int(i)]]['geom'].distance(p)<=b]
            primary=[units[k] for k in near if units[k]['geom'].covers(p)]
            inst=[c for c in a['candidates'] if c['distance_m']<=params['radius_m']];eligible=bool(inst) and not a.get('coordinate_conflict',False);conflict=False
            if len(primary)==1:
                u=primary[0];conflict=any(signature(segments[c['segment']]['tags'])!=tuple(u['signature']) for c in inst)
                if u['type']=='corridor':
                    eligible&=street(a['street'])==u['name_key'] or u['name_key'].endswith(street(a['street']))
                    if params['mode']=='axis_distance':eligible&=p.distance(axes[u['id']])<=params['radius_m']
            boundary=any(p.distance(u['geom'].boundary)<=b for u in primary)
            state,chosen,candidates=allocation(primary,near,eligible,conflict,boundary,params['node_policy'])
            events.append(dict(year=a['year'],expediente=a['expediente'],state=state,unit=chosen,candidates=candidates,level_conflict=conflict))
        assert len({(e['year'],e['expediente']) for e in events})==len(source)
        states[scenario['id']]=events
        for period in cfg['periods']:
            rows=count_envelopes(events,list(units.values()),period['years'])
            for r in rows:r.update(scenario=scenario['id'],period=period['id'])
            allrows+=rows;counts=Counter(e['state'] for e in events if e['year'] in period['years'])
            assert sum(counts.values())==sum(a['year'] in period['years'] for a in source)
            assert sum(r['resolved_events'] for r in rows)==counts['corridor']+counts['intersection']
            summaries.append(dict(scenario=scenario['id'],period=period['id'],states=dict(counts),total=sum(counts.values())))
    return allrows,summaries,states

