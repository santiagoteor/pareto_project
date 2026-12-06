"""Presentation precision is not a feasibility or epsilon tolerance."""
from math import isfinite
PRESENTATION = dict(cost_eur=2,distance_m=2,duration_s=2,coordinates=7,H=8,demand=0)
def equivalent(a,b,field=''):
    if isinstance(a,bool) or isinstance(b,bool):return type(a) is type(b) and a==b
    if isinstance(a,(int,float)) and isinstance(b,(int,float)):
        if not isfinite(a) or not isfinite(b):return a==b
        if field in ('load','Demand','accepted_visits','pending_visits','order'):return a==b
        tolerance=1e-7 if field=='duration_min' else 1e-6 if field in ('distance_m','travel_duration_s') else 1e-8
        return abs(a-b)<=tolerance
    if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(equivalent(a[k],b[k],k) for k in a)
    if isinstance(a,(tuple,list)) and isinstance(b,(tuple,list)):return len(a)==len(b) and all(equivalent(x,y,field) for x,y in zip(a,b))
    return type(a) is type(b) and a==b
