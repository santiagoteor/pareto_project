"""Objective-aware catalogue-constrained BR-CWS construction and ILS.

Clarke–Wright merges exist ONLY if the concatenated complete tour is registered.
Savings use actual evaluated euro/history objectives. GLIMS geometric ranked
sampling and route destruction are reused; distance-only acceptance is not.
"""
import itertools
import time
from collections import defaultdict
import numpy as np
from functools import lru_cache
try:
    from glims.routing.cws import _biased_candidate_positions
    from glims.routing.ils import _select_routes_to_destroy
except ModuleNotFoundError:
    from glims_dependency import _biased_candidate_positions,_select_routes_to_destroy
from framework import dominates, vector, TOL

class ScreeningBudget(Exception):pass


def ranking(objectives,method,parameter,scales):
    c,h=objectives
    if method=='epsilon':return (0. if h<=parameter+TOL else h-parameter,c)
    if method=='history':return (h,c)
    if method=='cost':return (c,h)
    offsets=scales[2:] if len(scales)==4 else (0.,0.)
    return (parameter*(c-offsets[0])/scales[0]+(1-parameter)*(h-offsets[1])/scales[1],c,h)


def sample_rank(count,rng,sampling='biased'):
    if sampling=='deterministic':return 0
    if sampling=='uniform':return int(rng.integers(count))
    if sampling!='biased':raise ValueError('Unknown ranked sampling policy')
    return next(_biased_candidate_positions(count,alpha_min=.05,alpha_max=.25,rng=rng,sampling_batch_size=1))


def cws_construct(domain,remaining,method,parameter,scales,rng,base=(),sampling='biased',screen=None):
    """Singleton initialization, directed endpoint merges, biased savings ranks.

    Uses full-plan epsilon violation first during historical-feasibility repair.
    No OD path concatenation: concatenation is an ORDER lookup, never geometry.
    """
    by_order=defaultdict(list)
    for i,t in enumerate(domain.tours):by_order[t.reference.order].append(i)
    singles=[]
    for i in remaining:
        if (i,) not in by_order:return None
        options=sorted(by_order[(i,)],key=lambda j:ranking((domain.tours[j].cost,domain.tours[j].history),method,parameter,scales))
        position=0 if len(options)==1 else sample_rank(len(options),rng,sampling)
        singles.append(options[position])
    chosen=singles
    def objective(plan):return (sum(domain.tours[i].cost for i in plan),sum(domain.tours[i].history for i in plan))
    while True:
        current=ranking(objective(list(base)+chosen),method,parameter,scales)
        merges=[]
        for a,b in itertools.permutations(range(len(chosen)),2):
            order=domain.tours[chosen[a]].reference.order+domain.tours[chosen[b]].reference.order
            if order not in by_order:continue
            for path_index in by_order[order]:
                if screen is not None:screen()
                proposal=[v for j,v in enumerate(chosen) if j not in (a,b)]+[path_index]
                rank=ranking(objective(list(base)+proposal),method,parameter,scales)
                if rank<current:merges.append((rank,tuple(sorted(proposal))))
        if not merges:return tuple(sorted(list(base)+chosen))
        merges=sorted(set(merges))
        position=sample_rank(len(merges),rng,sampling)
        chosen=list(merges[position][1])


def run(domain,method,parameter,seed,budget,warm_start=False,*,initial_plan=None,
        sampling='biased',iterative=True,neighborhoods=True,reconstruction=True,epsilon_guidance=True,
        maximum_screenings=None,normalization_scales=None):
    started=time.perf_counter();rng=np.random.default_rng(seed)
    before=dict(getattr(domain,'evaluation_stats',{}))
    guidance=method if epsilon_guidance or method!='epsilon' else 'cost'
    guidance_parameter=parameter if guidance==method else None
    singleton=[i for i,t in enumerate(domain.tours) if len(t.reference.order)==1]
    scales=(sum(domain.tours[i].cost for i in singleton) or 1.,sum(domain.tours[i].history for i in singleton) or 1.)
    if normalization_scales is not None:
        if len(normalization_scales)!=4 or not all(np.isfinite(normalization_scales)) or min(normalization_scales[:2])<=0:raise ValueError('Invalid independent normalization')
        scales=tuple(normalization_scales)
    archive={};evaluated=set();accepted=0;repair=0;attempts=0;incumbent=None;screenings=0;budget_exhausted=False
    def screen():
        nonlocal screenings
        if maximum_screenings is not None and screenings>=maximum_screenings:raise ScreeningBudget()
        screenings+=1
    def evaluate(plan):
        nonlocal incumbent
        result=domain.evaluate(plan);evaluated.add(tuple(sorted(plan)))
        obj=vector(result)
        # A validated nondominated archive is shared across epsilon repair
        # states, but epsilon-specific selections are explicitly feasible only.
        if not any(dominates(v['objectives'],obj) for v in archive.values()):
            for k in list(archive):
                if dominates(obj,archive[k]['objectives']):del archive[k]
            key=result['historical']['physical_identity']
            archive[key]=dict(plan=list(sorted(plan)),physical_identity=key,objectives=list(obj),lengths=result['lengths'],nodal=result['nodal'])
        row=dict(plan=list(sorted(plan)),physical_identity=result['historical']['physical_identity'],objectives=list(obj),lengths=result['lengths'],nodal=result['nodal'])
        if method!='epsilon' or obj[1]<=parameter+TOL:
            if incumbent is None or ranking(obj,method,parameter,scales)<ranking(incumbent['objectives'],method,parameter,scales):incumbent=row
        return ranking(obj,guidance,guidance_parameter,scales),obj
    current=initial_plan if initial_plan is not None else cws_construct(domain,range(1,len(domain.clients)+1),guidance,guidance_parameter,scales,rng,sampling=sampling)
    if current is None:current=domain.source_plans[int(rng.integers(len(domain.source_plans)))]
    rank,obj=evaluate(current)
    construction_violation=max(0.,obj[1]-parameter) if method=='epsilon' else None
    if warm_start and domain.source_plans:
        # An existing validated CWS/ILS incumbent is legitimate shared initial
        # information, not an exact-reference solution or feasibility oracle.
        source=min(domain.source_plans,key=lambda p:ranking((sum(domain.tours[i].cost for i in p),sum(domain.tours[i].history for i in p)),method,parameter,scales))
        source_rank,source_obj=evaluate(source)
        if source_rank<rank:current,rank,obj=source,source_rank,source_obj
    initial_violation=max(0.,obj[1]-parameter) if method=='epsilon' else None
    initial_objectives=list(obj);initial_identity=domain.evaluate(current)['historical']['physical_identity']
    best_feasible=None
    if method!='epsilon' or obj[1]<=parameter+TOL:best_feasible=(obj[0],current)
    # Catalogue neighborhoods replace one/two complete tours by other exact
    # covers of the same customer set. This changes sequencing, partition and
    # compatible path identity without inventing routing connectivity.
    @lru_cache(None)
    def covers(mask,slots=2):
        if not mask:return ((),)
        if slots==0:return ()
        bit=mask & -mask;ans=[]
        for i,t in enumerate(domain.tours):
            if t.mask & bit and t.mask & mask==t.mask:
                for tail in covers(mask ^ t.mask,slots-1):
                    ans.append(tuple(sorted((i,)+tail)))
        return tuple(sorted(set(ans)))
    for iteration in range(budget if iterative else 0):
        attempts+=1
        if not neighborhoods:
            try:proposal=cws_construct(domain,range(1,len(domain.clients)+1),guidance,guidance_parameter,scales,rng,sampling=sampling,screen=screen)
            except ScreeningBudget:budget_exhausted=True;break
        elif reconstruction and iteration%4==0:
            positions=_select_routes_to_destroy(len(current),min(100.,25.*(1+iteration%12//4)),rng)
            removed=[current[j] for j in positions]
            base=tuple(v for j,v in enumerate(current) if j not in positions)
            customers=sorted(i for t in removed for i in domain.tours[t].reference.order)
            try:proposal=cws_construct(domain,customers,guidance,guidance_parameter,scales,rng,base,sampling=sampling,screen=screen)
            except ScreeningBudget:budget_exhausted=True;break
        else:
            amount=min(len(current),1+int(rng.integers(2)))
            positions=set(int(v) for v in rng.choice(len(current),size=amount,replace=False))
            base=tuple(v for j,v in enumerate(current) if j not in positions)
            mask=0
            for j in positions:mask |= domain.tours[current[j]].mask
            choices=covers(mask)
            ranked=[]
            for replacement in choices:
                try:screen()
                except ScreeningBudget:budget_exhausted=True;break
                plan=tuple(sorted(base+replacement))
                # Exact cached TOUR contributions screen and rank; the full
                # evaluator alone certifies any chosen proposal/archive entry.
                o=(sum(domain.tours[i].cost for i in plan),sum(domain.tours[i].history for i in plan))
                ranked.append((ranking(o,guidance,guidance_parameter,scales),plan))
            if budget_exhausted:break
            if not ranked:continue
            ranked.sort()
            pick=sample_rank(len(ranked),rng,sampling)
            proposal=ranked[pick][1]
        if proposal is None:continue
        candidate_rank,candidate_obj=evaluate(proposal)
        if method=='epsilon' and candidate_obj[1]<=parameter+TOL:
            if best_feasible is None or candidate_obj[0]<best_feasible[0]-TOL:best_feasible=(candidate_obj[0],proposal)
        if candidate_rank<rank:
            if guidance=='epsilon' and rank[0]>TOL:repair+=1
            current,rank,obj=proposal,candidate_rank,candidate_obj;accepted+=1
        elif reconstruction and iteration%25==24:
            # ILS restart, not acceptance certified by an approximate score.
            try:restart=cws_construct(domain,range(1,len(domain.clients)+1),guidance,guidance_parameter,scales,rng,sampling=sampling,screen=screen)
            except ScreeningBudget:budget_exhausted=True;break
            if restart is not None:current=restart;rank,obj=evaluate(current)
    feasible=[v for v in archive.values() if method!='epsilon' or v['objectives'][1]<=parameter+TOL]
    winner=min(feasible,key=lambda x:ranking(x['objectives'],method,parameter,scales)) if feasible else None
    if incumbent is not None and (winner is None or ranking(incumbent['objectives'],method,parameter,scales)<ranking(winner['objectives'],method,parameter,scales)):winner=incumbent
    return dict(method=method,parameter=parameter,seed=seed,proposal_budget=budget,proposals=attempts,
                sampling=sampling,iterative=iterative,neighborhoods=neighborhoods,reconstruction=reconstruction,epsilon_guidance=epsilon_guidance,
                initial_objectives=initial_objectives,initial_identity=initial_identity,
                score_screenings=screenings,screening_budget=maximum_screenings,screening_budget_exhausted=budget_exhausted,
                evaluation_counts={k:v-before.get(k,0) for k,v in getattr(domain,'evaluation_stats',{}).items()},
                source_warm_start=warm_start,construction_epsilon_violation=construction_violation,
                distinct_evaluated=len(evaluated),accepted_moves=accepted,repair_moves=repair,
                initial_epsilon_violation=initial_violation,feasible_found=winner is not None,
                winner=winner,archive=list(archive.values()),normalization=scales,
                elapsed_seconds=time.perf_counter()-started)
