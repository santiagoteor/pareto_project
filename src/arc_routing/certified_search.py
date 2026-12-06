"""DP-aware BR-CWS/ILS; approved BR-G0 and preserved comparison variants.
Matrix scores rank proposals only. Complete DP determines acceptance.
"""
import random
from math import isfinite, log, log1p, sqrt
from collections import Counter


def canonical(routes):
    return tuple(sorted(tuple(r) for r in routes if r))


def biased_index(rng, n, triangular=False):
    if n < 1: raise ValueError('Empty savings list')
    if triangular:
        u=rng.random()
        return min(n-1, int(2*u*n*(n+1)/(2*n+1+sqrt((2*n+1)**2-4*u*n*(n+1)))))
    beta=rng.uniform(.05,.25)
    k=int(log1p(-rng.random())/log1p(-beta))
    return k if k<n else rng.randrange(n)


def solve_certified(oracle, seed, iterations, patience, candidate_limit=12, strategy="V0", *, preserve_local_diversity=True, initial_solutions=None):
    if candidate_limit < 1:
        raise ValueError('Positive candidate limit required')
    rng = random.Random(seed)
    engine = oracle.engine
    def guide(plan):
        return sum(oracle.arcscore.get((u,v),float('inf'))
                   for r in plan for u,v in zip((0,*r),(*r,0)))
    br=strategy in ('BR-G0','BR-T0','BR-G1','BR-T1')
    triangular=strategy.startswith('BR-T')
    if br: strategy='V1' if strategy.endswith('1') else 'V0'
    if strategy not in ('V0','V1','V2','V3'):raise ValueError(strategy)
    if strategy != 'V0':
        from statistics import median
        pairs={}
        for pair,pids in oracle.alternatives.items():
            pairs[pair]=[(oracle.cat['paths'][pid]['travel_cost_eur']+(oracle.rule.service_min/60*oracle.rule.labor_per_hour if pair[1] else 0),oracle.path_history[pid]) for pid in pids]
        cs=max(1e-9,median(min(c for c,h in v) for v in pairs.values()))
        hs=max(1e-9,median(min(h for c,h in v) for v in pairs.values()))
        matrix={pair:min(v,key=lambda x:((1-oracle.alpha)*x[0]/cs+oracle.alpha*x[1]/hs,x)) for pair,v in pairs.items()}
        cmat={pair:min(v)[0] for pair,v in pairs.items()}
        hmat={pair:min(h for c,h in v) for pair,v in pairs.items()}
        def estimates(plan):
            arcs=[(u,v) for r in plan for u,v in zip((0,*r),(*r,0))]
            c=sum(matrix[a][0] for a in arcs)+len(plan)*oracle.rule.preparation_min/60*oracle.rule.labor_per_hour
            h=sum(matrix[a][1] for a in arcs)
            return c,h,sum(cmat[a] for a in arcs)+len(plan)*oracle.rule.preparation_min/60*oracle.rule.labor_per_hour,sum(hmat[a] for a in arcs)
        oracle.guide_scales=[cs,hs]
    def screen(plan):
        return all(sum(engine.load[i] for i in r)<=oracle.rule.capacity for r in plan) and isfinite(guide(plan))
    def candidates(plan, merges_only=False, local_limit=None):
        seen=set()
        def add(routes):
            engine.check();p=canonical(routes)
            if p!=plan and p not in seen and screen(p):
                seen.add(p)
        for a,r in enumerate(plan):
            engine.check()
            for b,s in enumerate(plan):
                if a==b:continue
                add([t for k,t in enumerate(plan) if k not in (a,b)]+[r+s])
                if merges_only:continue
                for i,x in enumerate(r):
                    for j in range(len(s)+1):
                        add([t for k,t in enumerate(plan) if k not in (a,b)]+[r[:i]+r[i+1:],s[:j]+(x,)+s[j:]])
                for i,x in enumerate(r):
                    for j,y in enumerate(s):
                        add([t for k,t in enumerate(plan) if k not in (a,b)]+[r[:i]+(y,)+r[i+1:],s[:j]+(x,)+s[j+1:]])
            if not merges_only:
                for i in range(len(r)):
                    for j in range(i+1,len(r)):
                        add([t for k,t in enumerate(plan) if k!=a]+[r[:i]+r[i:j+1][::-1]+r[j+1:]])
                for i in range(1,len(r)):
                    add([t for k,t in enumerate(plan) if k!=a]+[r[:i],r[i:]])
        if strategy != 'V0':
            values={p:estimates(p) for p in seen}
            def scalar(p):
                c,h,_,_=values[p]
                if strategy=='V3' and oracle.epsilon is not None:
                    return (max(0.,h-oracle.epsilon),c,h,p)
                return ((1-oracle.alpha)*c/cs+oracle.alpha*h/hs,p)
            ranked=sorted(seen,key=scalar)
            oracle.stats['screened_candidates']+=len(ranked)
            if strategy in ('V2','V3'):
                selected=[];used=set();q=candidate_limit//4
                for ranking in (sorted(seen,key=lambda p:(values[p][2],p)),sorted(seen,key=lambda p:(values[p][3],p)),ranked):
                    for p in [p for p in ranking if p not in used][:q]:
                        selected.append(p);used.add(p)
                rest=[p for p in ranked if p not in used]
                return selected+rng.sample(rest,min(candidate_limit-len(selected),len(rest)))
            k=max(1,candidate_limit*3//4)
            return ranked[:k]+rng.sample(ranked[k:],min(candidate_limit-k,len(ranked[k:])))
        ranked=sorted(seen,key=lambda p:(guide(p),p))
        oracle.stats['screened_candidates']+=len(ranked)
        # Reserve a quarter of the budget for diverse proposals.
        limit=candidate_limit if local_limit is None else local_limit
        k=max(1,limit*3//4)
        random_tail=rng.sample(ranked[k:],min(limit-k,len(ranked[k:])))
        oracle._local_random_plans=set(random_tail)
        return ranked[:k]+random_tail
    def evaluate(plan):
        engine.check()
        limit=getattr(oracle,'plan_limit',None)
        if limit is not None and plan not in oracle.budget_plans and len(oracle.budget_plans)>=limit:
            oracle.stats['termination_plan_limit']=1
            return None
        row=oracle.evaluate(plan)
        return row if row['feasible'] else None
    if initial_solutions:
        for row in initial_solutions:
            if not row['feasible']:raise ValueError('Infeasible common initial solution')
            oracle.record(row)
        current=min(initial_solutions,key=oracle.preference)
        oracle.stats['common_initial_solutions']=len(initial_solutions)
    else:
        current=evaluate(canonical((i,) for i in range(1,oracle.n+1)))
    if current is None:
        from .feasible_start import service_plan,certify_start
        from time import perf_counter
        started=perf_counter();start_plan=service_plan(engine)
        oracle.stats['preparation_witness_reconstruction_seconds']+=perf_counter()-started
        current=evaluate(start_plan) # Full-plan query is charged by the normal budget mechanism.
        if current is None:raise ValueError('No certified complete starting plan within the approved budget')
        started=perf_counter();proof=certify_start(oracle,current)
        oracle.stats['preparation_witness_certification_seconds']+=perf_counter()-started
        oracle.stats['preparation_witness_fallback']+=1
        oracle.starting_plan_provenance={'kind':'deterministically_reconstructed_preparation_witness','plan':start_plan,'validation':proof,'charged_through_normal_evaluate':True}

    oracle.stats['certified_initial_incumbent']+=1
    oracle.initial_incumbent=dict(plan=current['plan'],objectives=current['objectives'],epsilon_admissible=oracle.epsilon is None or current['objectives'][1]<=oracle.epsilon+1e-8,provenance=getattr(oracle,'starting_plan_provenance',{'kind':'usual_initialization'}))
    best=current
    def better(a,b):return oracle.improves(oracle.preference(a),oracle.preference(b))
    if br:
        # Directed CWS: only tail-to-head merges; estimates never certify a plan.
        def arc(u,v):
            if strategy=='V0': return oracle.arcscore.get((u,v),float('inf'))
            c,h=matrix.get((u,v),(float('inf'),float('inf')))
            if not isfinite(c) or not isfinite(h): return float('inf')
            return (1-oracle.alpha)*c/cs+oracle.alpha*h/hs
        def rebuild(kept, freed):
            routes={i:(i,) for i in freed}; owner={i:i for i in freed}
            savings=[]
            for i in sorted(freed):
                for j in sorted(freed):
                    if i==j: continue
                    a,b,c=arc(i,0),arc(0,j),arc(i,j)
                    if all(isfinite(x) for x in (a,b,c)) and a+b-c>0:
                        savings.append((a+b-c,i,j))
            savings.sort(key=lambda x:(-x[0],x[1],x[2]))
            while savings:
                engine.check()
                _,i,j=savings.pop(biased_index(rng,len(savings),triangular))
                a,b=owner[i],owner[j]
                if a==b: continue
                r,t=routes[a],routes[b]
                if r[-1]!=i or t[0]!=j: continue
                if sum(engine.load[x] for x in r+t)>oracle.rule.capacity: continue
                routes[a]=r+t;del routes[b]
                for x in t:owner[x]=a
            return canonical([*kept,*routes.values()])
        def proposals(base, percent, limit):
            seen=set();rows=[]
            for _ in range(limit):
                engine.check()
                count=min(len(base),max(1,round(len(base)*percent/100)))
                removed=set(rng.sample(range(len(base)),count))
                p=rebuild([r for k,r in enumerate(base) if k not in removed], [x for k,r in enumerate(base) if k in removed for x in r])
                oracle.stats['br_reconstruction_proposals']+=1
                if p in seen or not screen(p):continue
                seen.add(p)
                row=evaluate(p)
                if row is not None:rows.append(row)
            return rows
        # Same bounded number of full-plan evaluations for both distributions.
        initial=proposals(canonical(current['plan']),100,candidate_limit)
        if initial:
            trial=min(initial,key=oracle.preference)
            if better(trial,best):current=best=trial
        stale=0;percent=0;full=0
        for step in range(iterations):
            percent=min(100,percent+10)
            budget=max(1,candidate_limit//3)
            options=proposals(canonical(current['plan']),percent,budget)
            base=min(options,key=oracle.preference) if options else current
            local=[]
            selected=candidates(canonical(base['plan']),local_limit=candidate_limit-budget if preserve_local_diversity else None)[:candidate_limit-budget]
            for p in selected:
                before=oracle.stats.get('evaluation_requests',0)
                r=evaluate(p)
                if oracle.stats.get('evaluation_requests',0)>before:
                    oracle.stats['local_candidates_evaluated']+=1
                    oracle.stats['local_random_candidates_evaluated']+=int(p in getattr(oracle,'_local_random_plans',set()))
                if r is not None:local.append(r)
            options.extend(local)
            if options:
                trial=min(options,key=oracle.preference)
                if better(trial,current):current=trial
                else:oracle.stats['br_rejected_nonimproving_perturbations']+=1
            if better(current,best):best=current;stale=0;percent=0;full=0
            else:
                stale+=1
                if percent==100:
                    full+=1
                    if full>=2:percent=0;full=0
            oracle.profile_history.append(dict(iteration=step+1,best_objectives=best['objectives'],current_objectives=current['objectives'],distinct_plans=oracle.stats['distinct_plans'],destruction_percentage=percent))
            if stale>=patience or oracle.stats.get('termination_plan_limit',0):break
        oracle.stats['search_iterations']=step+1 if iterations else 0
        oracle.stats['termination_patience']=int(stale>=patience)
        oracle.final_incumbent=dict(plan=best['plan'],objectives=best['objectives'],epsilon_admissible=oracle.epsilon is None or best['objectives'][1]<=oracle.epsilon+1e-8)
        return best
    # Feasible improving merges only; no forced collapse into one tour.
    for _ in range(oracle.n-1):
        options=[r for p in candidates(canonical(current['plan']),True) if (r:=evaluate(p)) is not None]
        if not options:break
        trial=min(options,key=oracle.preference)
        if not better(trial,current):break
        current=best=trial;oracle.stats['certified_merges']+=1
    stale=0
    for step in range(iterations):
        options=[r for p in candidates(canonical(current['plan'])) if (r:=evaluate(p)) is not None]
        if not options:break
        trial=min(options,key=oracle.preference)
        if better(trial,current):current=trial
        else:
            current=rng.choice(options);oracle.stats['feasible_perturbations']+=1
        if better(current,best):best=current;stale=0
        else:stale+=1
        oracle.profile_history.append(dict(iteration=step+1,best_objectives=best['objectives'],current_objectives=current['objectives'],distinct_plans=oracle.stats['distinct_plans']))
        if stale>=patience:break
    oracle.stats['search_iterations']=step+1 if iterations and 'step' in locals() else 0
    oracle.stats['termination_patience']=int(stale>=patience)
    oracle.final_incumbent=dict(plan=best['plan'],objectives=best['objectives'],epsilon_admissible=oracle.epsilon is None or best['objectives'][1]<=oracle.epsilon+1e-8)
    return best
