"""Finite acquired-path Heldâ€“Karp with tour partitioning, not full-network exactness."""
from collections import defaultdict
from .catalogue import last_moving
from .path_dp import Label,LabelLimit,objective_front,evaluation_scope

@evaluation_scope
def held_karp(engine):
    n=engine.n
    if n>10:raise ValueError('This bounded reference is restricted to at most10 customers')
    full=(1<<n)-1;loads=[0.]*(full+1)
    for mask in range(1,full+1):
        bit=mask&-mask;loads[mask]=loads[mask^bit]+engine.load[bit.bit_length()]
    states={0:{(0,None):[engine.initial_label(0.,engine.rule.preparation_min)]}}
    tours={};visited_states=0
    for mask in range(full+1):
        engine.check();current=states.pop(mask,{})
        if not current:continue
        closed=[]
        for (last,state_key),labels in current.items():
            incoming=last_moving(engine.cat,labels[0])
            visited_states+=1
            if mask:
                for pid in engine.options.get((last,0),()):
                    if not engine.compatible(last,incoming,pid):continue
                    p=engine.cat['paths'][pid]
                    for a in labels:
                        duration=a.duration+p['duration_s']/60
                        if duration<=engine.rule.maximum_duration_min+1e-8:
                            finished=engine.finish_label(engine.extend_label(a,pid,duration,a.order))
                            if finished is not None:engine.insert(closed,finished)
            for next_stop in range(1,n+1):
                bit=1<<(next_stop-1)
                if mask&bit or loads[mask|bit]>engine.rule.capacity:continue
                for pid in engine.options.get((last,next_stop),()):
                    if incoming is not None and not engine.compatible(last,incoming,pid):continue
                    p=engine.cat['paths'][pid]
                    for a in labels:
                        duration=a.duration+engine.rule.service_min+p['duration_s']/60
                        if duration>engine.rule.maximum_duration_min+1e-8:continue
                        label=engine.extend_label(a,pid,duration,a.order+(next_stop,),engine.rule.service_min/60*engine.rule.labor_per_hour)
                        destination=states.setdefault(mask|bit,{}).setdefault((next_stop,engine.continuation_key(pid,label)),[])
                        engine.insert(destination,label)
        if closed:tours[mask]=objective_front(closed)
        active=sum(len(v) for layer in states.values() for v in layer.values())
        engine.stats['maximum_active_exact_labels']=max(engine.stats['maximum_active_exact_labels'],active)
        if active>engine.max_labels:raise LabelLimit('Exact live-label guard; no partial optimum reported')
    # Independent tours: no invented fleet/shift coupling. Thus C,H pruning is
    # sufficient after a complete feasible tour, despite reporting total time.
    covers={0:[Label(0.,0.,0.)]}
    for mask in range(full):
        engine.check();labels=covers.pop(mask,[])
        if not labels:continue
        remaining=full^mask;first=remaining&-remaining;subset=remaining
        while subset:
            if subset&first and subset in tours:
                bucket=covers.setdefault(mask|subset,[])
                for a in labels:
                    for b in tours[subset]:
                        engine.stats['partition_combinations']+=1
                        if engine.stats['partition_combinations']%256==0:engine.check()
                        c=a.cost+b.cost;h=a.history+b.history
                        if any(x.cost<=c and x.history<=h for x in bucket):continue
                        bucket[:]=[x for x in bucket if not(c<=x.cost and h<=x.history)]
                        bucket.append(Label(c,h,a.duration+b.duration,a.paths+b.paths,parts=a.parts+(b,)))
                        if len(bucket)>engine.max_labels:raise LabelLimit('Exact partition-label guard; no partial optimum reported')
            subset=(subset-1)&remaining
    engine.stats['held_karp_states']=visited_states;engine.stats['feasible_tour_masks']=len(tours)
    return objective_front(covers.get(full,[]))
