"""External arbitrary-route adapter using the unchanged spatial pipeline's units/rules."""
import importlib.util
import json
from collections import Counter,defaultdict
from portable_runtime import Path

from pyproj import Transformer
from shapely.geometry import LineString,Point,shape
from shapely.ops import transform,substring
from shapely.strtree import STRtree

M=Transformer.from_crs(4326,25831,always_xy=True).transform


def read(p):return json.loads(p.read_text(encoding='utf-8'))


class HistoricalEvaluator:
    def __init__(self,spatial_run,history):
        self.spatial_run=spatial_run;self.history=history
        features=read(spatial_run/'units.geojson')['features']
        self.units={f['properties']['id']:dict(**f['properties'],geom=transform(M,shape(f['geometry']))) for f in features}
        self.ul=list(self.units.values());self.tree=STRtree([u['geom'] for u in self.ul])
        self.edges=defaultdict(list);self.coords={};self.segment_map={}
        self.visit_options=read(spatial_run/'visit_rules.json') if (spatial_run/'visit_rules.json').exists() else {}
        physical_source=spatial_run/'segments.geojson'
        if not physical_source.exists():physical_source=history/'e0-run-v1/segments.geojson'
        for f in read(physical_source)['features']:
            s=f['properties'];coords=[M(*p) for p in f['geometry']['coordinates']]
            self.segment_map[s['id']]=s
            self.coords.update(zip(s['nodes'],coords))
            for u,v in zip(s['nodes'],s['nodes'][1:]):
                self.edges[(u,v)].append(s);self.edges[(v,u)].append(s)
        self.relations={(r['segment'],r['unit']):r['status'] for r in read(spatial_run/'relations.json')}
        self.indicators=read(spatial_run/'indicators.json')
        import visits
        self.rules=visits

    def geometry_ledger(self,body,route_id):
        r=body['routes'][0];ledger=[];interval=0
        for leg_i,leg in enumerate(r['legs']):
            ann=leg['annotation'];nodes=[str(n) for n in ann['nodes']];dist=ann['distance']
            assert len(nodes)==len(dist)+1
            for i,(u,v,d) in enumerate(zip(nodes,nodes[1:],dist)):
                ledger.extend(self.interval_ledger(body,leg_i,i,len(dist),u,v,d,route_id,interval));interval+=1
        total=sum(x['osrm_m'] for x in ledger)
        assert abs(total-sum(sum(l['annotation']['distance']) for l in r['legs']))<1e-5
        return ledger

    def interval_ledger(self,body,leg_i,i,interval_count,u,v,d,route_id,key):
        ledger=[]
        matches={s['id']:s for s in self.edges.get((u,v),[])}
        if len(matches)!=1 or d<=1e-8:
            ledger.append(dict(route=route_id,interval=key,u=u,v=v,osrm_m=d,
                state='zero_distance' if d<=1e-8 else 'unmatched_physical',unit=None,evidence=[],
                reason='multiple_or_missing_original_edges' if len(matches)!=1 else None));return ledger
        s=next(iter(matches.values()));line=LineString([self.coords[u],self.coords[v]])
        start=line.project(Point(M(*body['waypoints'][leg_i]['location']))) if i==0 else 0
        stop=line.project(Point(M(*body['waypoints'][leg_i+1]['location']))) if i==interval_count-1 else line.length
        part=substring(line,start,stop)
        if stop<start or part.geom_type!='LineString' or part.length<=0 or abs(part.length-d)>max(1,.02*d):
            ledger.append(dict(route=route_id,interval=key,u=u,v=v,osrm_m=d,state='uncertain_geometry',unit=None,evidence=[],reason='endpoint_or_length_inconsistency'));return ledger
        possible=[self.ul[int(j)] for j in self.tree.query(part)];cuts={0.,part.length}
        for unit in possible:
            hit=part.intersection(unit['geom'].boundary)
            for g in list(hit.geoms) if hasattr(hit,'geoms') else [hit]:
                if g.is_empty:continue
                if g.geom_type=='Point':cuts.add(part.project(g))
                elif g.geom_type=='LineString':cuts.update([part.project(Point(g.coords[0])),part.project(Point(g.coords[-1]))])
        cut=sorted(cuts)
        for lo,hi in zip(cut,cut[1:]):
            if hi-lo<1e-8:continue
            point=part.interpolate((lo+hi)/2);evidence=[]
            for unit in possible:
                if unit['geom'].covers(point):
                    status=self.relations.get((s['id'],unit['id']),'pending_geometry')
                    evidence.append(dict(unit=unit['id'],status='pending' if status.startswith('pending') else status))
            usable=[e for e in evidence if e['status']!='rejected'];accepted=[e for e in usable if e['status'] in ('lineage','context_accepted')]
            if len(usable)==len(accepted)==1:state='accepted';chosen=accepted[0]['unit']
            else:state='pending' if usable else 'rejected' if evidence else 'outside';chosen=None
            ledger.append(dict(route=route_id,interval=key,u=u,v=v,segment=s['id'],osrm_m=d*(hi-lo)/part.length,
                edge_start_m=start+lo,edge_end_m=start+hi,state=state,unit=chosen,evidence=evidence,
                source_area=s['tags'].get('area')=='yes'))
        return ledger

    def visits(self,ledger):
        cache=getattr(self,'_visits_cache',None)
        if cache is None:self._visits_cache=cache={}
        key=id(ledger)
        if key in cache and cache[key][0] is ledger:return cache[key][1]
        involved={e['unit'] for p in ledger for e in p['evidence'] if self.units[e['unit']]['type']=='intersection'}
        visits=[]
        for j in self.ul:
            if j['type']!='intersection' or j['id'] not in involved:continue
            # Unknown physical geometry cannot prove a new exit/reentry.
            tokens=['inside' if any(e['unit']==j['id'] for e in p['evidence']) else
                    'unknown' if p['state'] in ('unmatched_physical','uncertain_geometry') else 'outside' for p in ledger]
            for n,ep in enumerate(self.rules.episodes(tokens),start=1):
                a,b=ep['start'],ep['end'];pending=ep['unknown_gap'];touch=set();ins=[];outs=[]
                for p in ledger[a:b]:
                    e=next((e for e in p['evidence'] if e['unit']==j['id']),None)
                    if e is None:pending=True;continue
                    pending|=e['status'] not in ('lineage','context_accepted')
                    part=substring(LineString([self.coords[p['u']],self.coords[p['v']]]),p['edge_start_m'],p['edge_end_m'])
                    for node in j['nodes']:
                        if part.distance(Point(self.coords[node]))<=.2:
                            touch.add(node)
                            if p['v']==node:ins.append((node,p['u']))
                            if p['u']==node:outs.append((node,p['v']))
                origin=a==0;dest=b==len(ledger)
                typ=self.rules.classify_visit(origin,dest,ins[0] if ins else None,outs[-1] if outs else None,
                    bool(touch or origin or dest) and not pending,pending)
                extra={}
                if getattr(self,'visit_options',{}).get('ordered_gate_passages'):
                    extra=dict(episode=n,start_piece=a,end_piece=b,resolution='legacy_confirmed' if typ!='pending' else 'pending',
                               pending_reason=None if typ!='pending' else 'no_verified_entry_exit_pair')
                    if typ=='pending' and not ep['unknown_gap'] and not origin and not dest:
                        pairs=self.ordered_gate_pairs(ledger,a,b,j)
                        if pairs:
                            first,last=pairs[0],pairs[-1]
                            typ=self.rules.classify_visit(False,False,tuple(first['entry_arm']),tuple(last['exit_arm']),True)
                            extra.update(resolution='ordered_osm_gate_passage',pending_reason=None,gate_pairs=pairs)
                    elif typ=='pending' and ep['unknown_gap']:extra['pending_reason']='unmatched_geometry_gap'
                    elif typ=='pending' and (origin or dest):extra['pending_reason']='origin_destination_membership_uncertain'
                visits.append(dict(unit=j['id'],type=typ,accepted=typ!='pending',reentry=n>1,
                    origin_inside=origin,destination_inside=dest,**extra))
        cache[key]=(ledger,visits)
        return visits

    def ordered_gate_pairs(self,ledger,a,b,j):
        """A node ID and adjacent traversals prove a passage, not buffer proximity."""
        incoming=[];outgoing=[]
        for pos in range(a,b):
            p=ledger[pos]
            if p.get('segment') not in self.segment_map or p.get('source_area'):continue
            s=self.segment_map[p['segment']]
            if tuple(s['tags'].get(k) for k in ('layer','level','bridge','tunnel'))!=tuple(j['signature']):continue
            if p['state'] in ('unmatched_physical','uncertain_geometry','zero_distance'):continue
            length=Point(self.coords[p['u']]).distance(Point(self.coords[p['v']]))
            if p['v'] in j['nodes'] and abs(p['edge_end_m']-length)<=.2:incoming.append((pos,p['v'],p['u'],p['interval']))
            if p['u'] in j['nodes'] and p['edge_start_m']<=.2:outgoing.append((pos,p['u'],p['v'],p['interval']))
        pairs=[]
        for i,node,previous,interval in incoming:
            matches=[x for x in outgoing if x[0]>i and x[1]==node and all(p['osrm_m']<=1e-8 for p in ledger[i+1:x[0]])]
            if not matches:continue
            exit_pos,_,following,exit_interval=min(matches)
            pairs.append(dict(node=node,entry_arm=[node,previous],exit_arm=[node,following],
                              entry_piece=i,exit_piece=exit_pos,entry_interval=interval,exit_interval=exit_interval))
        return pairs

    def evaluate_solution(self,ledgers,scenario,period):
        indicators={r['unit']:r for r in self.indicators if r['scenario']==scenario and r['period']==period}
        if not indicators:raise ValueError('Unknown spatial scenario/period')
        state_m=Counter();lo=hi=0.;linear_support=0.;allvisits=[]
        for ledger in ledgers:
            allvisits+=self.visits(ledger)
            for p in ledger:
                d=p['osrm_m']
                if p['state']=='accepted':
                    unit=self.units[p['unit']];state_m[unit['type']]+=d
                    if unit['type']=='corridor':
                        ind=indicators[unit['id']]
                        if ind['density_lower'] is None:continue
                        linear_support+=d;lo+=ind['density_lower']*d/1000;hi+=ind['density_upper_envelope']*d/1000
                else:
                    state_m[p['state']]+=d
                    if p['state']=='pending' and scenario!='pending_excluded':
                        values=[indicators[e['unit']]['density_upper_envelope'] for e in p['evidence']
                            if e['status']!='rejected' and self.units[e['unit']]['type']=='corridor'
                            and indicators[e['unit']]['density_upper_envelope'] is not None]
                        if values:hi+=max(values)*d/1000;linear_support+=d
        nodes=[]
        for uid in sorted({v['unit'] for v in allvisits}):
            vv=[v for v in allvisits if v['unit']==uid];ind=indicators[uid]
            nodes.append(dict(unit=uid,resolved_historical_events=ind['resolved_events'],possible_events=ind['uncertain_candidate_events'],
                accepted_visits=sum(v['accepted'] for v in vv),pending_visits=sum(not v['accepted'] for v in vv)))
        return dict(scenario=scenario,period=period,lengths_m=dict(state_m),
            historical_linear_partial_lower=lo if linear_support else None,
            historical_linear_partial_upper=hi if linear_support else None,
            full_route_historical_score=None,nodal_component=nodes,
            nodal_events_distinct_visited_units=sum(n['resolved_historical_events'] for n in nodes if n['accepted_visits']>0),
            nodal_events_candidate_only_units=sum(n['resolved_historical_events'] for n in nodes if n['accepted_visits']==0),
            accepted_visits=sum(v['accepted'] for v in allvisits),pending_visits=sum(not v['accepted'] for v in allvisits),
            visits=allvisits)
