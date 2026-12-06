"""Reconstruct the preparation service witness without a new search operator."""
def service_plan(engine):
    groups=[];missing=[]
    for i in range(1,engine.n+1):
        if engine.fixed_tour((i,)):groups.append((i,))
        else:missing.append(i)
    for i in missing[:]:
        placed=False
        for k,g in enumerate(groups):
            for pos in range(len(g)+1):
                order=g[:pos]+(i,)+g[pos:]
                if sum(engine.load[j] for j in order)>engine.rule.capacity:continue
                if engine.fixed_tour(order):groups[k]=order;placed=True;break
            if placed:break
        if placed:missing.remove(i)
    if missing:raise ValueError('No certified complete service witness after singleton/group insertion; customers '+str(missing))
    return tuple(sorted(groups))

def certify_start(oracle,row):
    engine=oracle.engine
    if hasattr(engine,'bundle'):
        from .certification import annotate,certify
        from .common import load_rules
        return certify([annotate(row)],engine.cat,engine.instance,engine.rule,engine.bundle,load_rules()[3],engine.visit_index,engine.partition)
    # Non-combined test/legacy consumers still verify exact DP feasibility.
    if not row['feasible']:raise ValueError('Uncertifiable service witness')
    return {'exact_DP_operationally_feasible':True}
