"""Validated coefficient import boundary; no SPF fit or implicit imputation.

Corridor and intersection means remain distinct. A future caller can pass
corridor_rates(required_units) to FixedPlanDP without changing its algorithm.
"""
from dataclasses import dataclass
from math import isfinite

GROUP={'driving':'motorised','cycling':'cycling','walking':'pedestrian'}

@dataclass(frozen=True)
class RateBundle:
    payload:dict
    @classmethod
    def parse(cls,data,*,mode,years,allow_test_fixture=False):
        if data.get('schema')!='vehicles-rates-1':raise ValueError('Unknown coefficient schema')
        if data.get('group')!=GROUP[mode] or data.get('years')!=sorted(set(years)):raise ValueError('Modal group or historical period mismatch')
        if not data.get('source') or not data.get('units'):raise ValueError('Source and units required')
        status=data.get('status')
        if status=='synthetic_test' and not allow_test_fixture:raise ValueError('Synthetic coefficients cannot enter a scientific run')
        if status not in ['validated','synthetic_test']:raise ValueError('Pending coefficients cannot be activated')
        for component in ['corridors','intersections','predicted_path_contributions']:
            for uid,record in data.get(component,{}).items():
                value=record.get('mean')
                if value is not None and (not isinstance(value,(int,float)) or not isfinite(value) or value<0):raise ValueError('Invalid historical mean: '+uid)
                if record.get('kind') not in ['observed','estimated','predicted','unknown']:raise ValueError('Explicit coefficient kind required')
                if value is None and record['kind']!='unknown':raise ValueError('Absent mean must remain unknown')
                if not record.get('provenance'):raise ValueError('Per-unit coefficient provenance required')
        return cls(data)
    def corridor_rates(self,required_units):
        rates={}
        for unit in required_units:
            record=self.payload.get('corridors',{}).get(unit)
            if not record or record['mean'] is None:raise ValueError('No valid corridor coefficient for '+unit+'; no zero/mean fallback')
            rates[unit]=float(record['mean'])
        return rates
    def intersection_rates(self):
        return {u:r['mean'] for u,r in self.payload.get('intersections',{}).items()}
    def predicted_components(self):
        """Export separately for validation; never silently add them to H."""
        return dict(self.payload.get('predicted_path_contributions',{}))
    def combined_objective(self,catalogue,tours,*,visit_index,partition):
        from .combined_history import evaluate_combined
        if getattr(visit_index,'visit_policy',None)!='circulation':
            raise ValueError('Approved circulation visit policy required')
        return evaluate_combined(self,catalogue,tours,visit_index=visit_index,exclude_origin=False,partition=partition)
