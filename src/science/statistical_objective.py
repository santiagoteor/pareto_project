"""One model interface over the existing authoritative complete-tour domain."""
from collections import Counter
from dataclasses import replace
import numpy as np
from evaluator import MODE_GROUP
from extension_projection import ProjectedDomain


class ModelDomain:
    def __init__(self,base,coefficients,events,years,unit_rates,model,units):
        self.base=base;self.coefficients=coefficients;self.observed=ProjectedDomain(base,coefficients,events,years)
        self.clients,self.mode,self.scenario=base.clients,base.mode,base.scenario
        self.source_plans=base.source_plans;self.rates=unit_rates;self.model=model;self.units=units
        self.histories=[]
        for c in coefficients:
            missing=[u for u in c['unit_lengths_m'] if u not in unit_rates and base.oracle.context.units[u]['denominator_valid']]
            if missing:raise ValueError('Model cannot evaluate known valid route units: '+str(missing[:3]))
            self.histories.append(sum(l/1000*unit_rates[u] for u,l in c['unit_lengths_m'].items() if u in unit_rates))
        if any(not np.isfinite(h) or h<0 for h in self.histories):raise ValueError('Invalid model coefficient')
        self.tours=[replace(t,history=h) for t,h in zip(base.tours,self.histories)]
        self.evaluation_stats=Counter();self.cache={}

    def evaluate(self,plan):
        key=tuple(sorted(plan));self.evaluation_stats['requests']+=1
        if key not in self.cache:
            result=dict(self.observed.evaluate(key))
            result.update(observed_linear_reference=result['linear_observed_index'],linear_observed_index=sum(self.histories[i] for i in key),
                          historical_model=self.model,historical_units=self.units,model_based=self.model!='observed',unsupported_is_zero=False,
                          full_route_index=None,objective_is_partial=True,estimated_additional_support_m=0.)
            self.cache[key]=result
        return self.cache[key]

    def validate(self,plan):
        result=self.evaluate(plan);reference=self.observed.validate(plan)
        direct={}
        for i in plan:
            for u,length in self.coefficients[i]['unit_lengths_m'].items():direct[u]=direct.get(u,0.)+length
        expected=sum(v/1000*self.rates[u] for u,v in direct.items() if u in self.rates)
        if abs(expected-result['linear_observed_index'])>1e-8:raise ValueError('Unit/tour/solution aggregation mismatch')
        if self.model=='observed' and abs(expected-reference['linear_observed_index'])>1e-8:raise ValueError('Observed reference changed')
        if result['cost']!=reference['cost'] or result['lengths']!=reference['lengths'] or result['nodal']!=reference['nodal']:raise ValueError('Operational/support/nodal regression')
        canonical=self.base.evaluate(plan)
        tours=canonical['tours']
        result['operational']=dict(cost_components=canonical['cost'],feasibility=canonical['feasibility'],tours=tours,tour_count=len(tours),
                                   total_distance_m=sum(t['distance_m'] for t in tours),summed_tour_duration_min=sum(t['duration_min'] for t in tours),
                                   pushing_bike_m=sum(t['pushing_bike_m'] for t in tours) if all(t.get('pushing_bike_measurement_available') for t in tours) else None,
                                   summed_duration_is_not_a_single_courier_shift=True)
        return result
