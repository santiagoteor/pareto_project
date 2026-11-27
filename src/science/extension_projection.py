"""Exact additive composition of individually validated complete tours.

This changes computation, not spatial matching or costs. Canonical full-solution
checks are required on every reported front. Windows use actual observed years.
"""
import copy
from collections import Counter,defaultdict
from dataclasses import replace
from evaluator import MODE_GROUP
from solution_collection import physical_identity


def distinct_vectors(rows):
    vectors=[]
    for r in rows:
        v=r['objectives']
        if not any(max(abs(a-b) for a,b in zip(v,w))<=1e-9 for w in vectors):vectors.append(v)
    return vectors


def load_case(folder):
    from evaluator import ROOT,HistoricalOracle,PathCatalogue,read
    from framework import Domain,Tour
    from regression import HERE,setup
    cfg,methods,rules,cost=setup(HERE/'config.json');meta=read(folder/'domain.json');cs=read(folder/'tour_coefficients.json')
    instance=read(folder.parent/'instances'/('-'.join(folder.name.split('-')[:2])+'.json'))
    mode=folder.name.split('-')[-1];hist=ROOT/'outputs/harmonized-history'
    oracle=HistoricalOracle(hist/'support',ROOT/cfg['history_root'],hist/'events_enriched.json',methods['context_history'],hist/'osrm_u2.sqlite',read(ROOT/cfg['profiles']),memoize_visits=True)
    first=next(iter(meta['catalogue'].values()))
    d=Domain(instance['scenario_id'],mode,PathCatalogue(),oracle,instance['clients'],meta['instance_sha256'],rules[mode],cfg['tolerances'],cost,first['routing_identity_namespace'])
    for c in cs:
        row=meta['catalogue'][c['reference']['path_id']];raw=row['sources'][0];body=read(raw);body=body.get('payload',body);e=row['order_sources'][0]
        ref=d.catalogue.register(d.scenario,mode,c['reference']['order'],body,raw,row['profile'],row['expected_snaps'],row['routing_identity_namespace'],(e['path'],e['tour_index']))
        if ref.path_id!=c['reference']['path_id']:raise ValueError('Replay contract changed')
        idx=len(d.tours);d.tours.append(Tour(ref,c['mask'],c['baseline_cost'],c['baseline_h'],c['result']));d.by_physical[c['physical_identity']]=idx;d.reference_cache[ref.path_id]=idx
    d.source_plans=[tuple(p) for p in meta['source_plans']]
    return d,cs


class ProjectedDomain:
    def __init__(self,base,coefficients,events,years):
        self.base=base;self.coefficients=coefficients;self.events=events;self.years=years
        self.scenario,self.mode,self.clients=base.scenario,base.mode,base.clients
        self.source_plans=base.source_plans;self.full_cache={};self.evaluation_stats=Counter()
        self.weights=[c['unit_lengths_m'] for c in coefficients]
        self.histories=[events.describe(w,base.oracle.context.units,years)['linear_observed_proxy_events_per_year'][MODE_GROUP[self.mode]] for w in self.weights]
        if any(h is None for h in self.histories):raise ValueError('Undefined tour history; no zero imputation')
        self.tours=[replace(t,history=h) for t,h in zip(base.tours,self.histories)]
        self.bodies=[base.catalogue._entries[t.reference.path_id]['body'] for t in base.tours]

    def evaluate(self,plan):
        self.evaluation_stats['requests']+=1;plan=tuple(sorted(plan))
        if plan in self.full_cache:self.evaluation_stats['cache_hits']+=1;return self.full_cache[plan]
        covered=0
        for i in plan:
            mask=self.tours[i].mask
            if covered&mask:raise ValueError('Duplicate customer delivery')
            covered|=mask
        if covered!=(1<<len(self.clients))-1:raise ValueError('Missing customer delivery')
        cost=sum(self.tours[i].cost for i in plan);h=sum(self.tours[i].history for i in plan)
        lengths={k:sum(self.base.tours[i].result['lengths'][k] for i in plan) for k in self.base.tours[0].result['lengths']}
        if abs(lengths['annotated_m']-sum(lengths[k] for k in ('valid_linear_m','invalid_denominator_m','intersection_m','unassociated_m')))>1e-5:raise ValueError('Coverage not conserved')
        nodes=defaultdict(Counter)
        for i in plan:
            for v in self.coefficients[i]['historical_base_nodal']:
                nodes[v['unit']]['accepted']+=v['accepted_visits'];nodes[v['unit']]['pending']+=v['pending_visits']
        accepted={u for u,r in nodes.items() if r['accepted']};pending={u for u,r in nodes.items() if r['pending']}-accepted
        known=self.events.selected(accepted);pendingevents=self.events.selected(pending);possible=self.events.selected(accepted|pending,True)-known
        nodal=dict(confirmed_distinct_units=len(accepted),confirmed_visits=sum(v['accepted'] for v in nodes.values()),pending_visits=sum(v['pending'] for v in nodes.values()),
                   confirmed_event_counts=self.events.counts(known),confirmed_events_at_pending_visit_units=self.events.counts(pendingevents),candidate_only_event_counts=self.events.counts(possible),
                   confirmed_events_per_distinct_intersection_year={g:len(known&ids)/len(accepted)/self.years if accepted else None for g,ids in self.events.groups.items()})
        identity=physical_identity(self.mode,[self.tours[i].reference.order for i in plan],[self.bodies[i] for i in plan],self.clients,self.base.identity_namespace)
        result=dict(cost=dict(total_eur=cost),linear_observed_index=h,lengths=lengths,nodal=nodal,historical=dict(physical_identity=identity),
                    evaluation_scope='Exact additive validated complete-tour composition; final fronts canonical-checked',objective_is_partial=True,full_route_index=None)
        self.full_cache[plan]=result;self.evaluation_stats['additive_compositions']+=1;return result

    def validate(self,plan):
        projected=self.evaluate(plan);canonical=self.base.evaluate(plan)
        for key in ('cost','lengths'):
            ks=['total_eur'] if key=='cost' else list(projected[key])
            for k in ks:
                tolerance=self.base.adapter.tolerance['length_conservation_m'] if key=='lengths' else self.base.adapter.tolerance['numerical_absolute']
                if abs(projected[key][k]-canonical[key][k])>tolerance:raise ValueError('Canonical additive '+key+' differs')
        if projected['historical']['physical_identity']!=canonical['historical']['physical_identity']:raise ValueError('Physical identity differs')
        unit_lengths=defaultdict(float)
        for i in plan:
            for u,l in self.weights[i].items():unit_lengths[u]+=l
        canonical_units=canonical.get('association_unit_lengths_m')
        if canonical_units is None or set(unit_lengths)!=set(canonical_units):raise ValueError('Canonical corridor membership differs')
        if any(abs(length-canonical_units[u])>self.base.adapter.tolerance['length_conservation_m'] for u,length in unit_lengths.items()):raise ValueError('Canonical per-corridor length differs')
        expected=self.events.describe(unit_lengths,self.base.oracle.context.units,self.years)['linear_observed_proxy_events_per_year'][MODE_GROUP[self.mode]]
        if expected is None or abs(expected-projected['linear_observed_index'])>1e-8:raise ValueError('Window additivity differs')
        if self.years==2:
            if abs(canonical['linear_observed_index']-projected['linear_observed_index'])>1e-8 or canonical['nodal']!=projected['nodal']:raise ValueError('Baseline history/nodal composition differs')
        self.evaluation_stats['canonical_full_validations']+=1
        return projected
