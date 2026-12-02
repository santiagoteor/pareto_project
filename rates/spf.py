"""Negative binomial (NB2) safety performance functions for corridors.

log mu = log(years) + b0 + bL log(longitud_km) + road-type dummies (reference: local)
         + oneway + carril_bici

bL is estimated, not fixed at 1. The fixed-offset form (log mu = log(longitud_km * years) + ...)
is PROPORTIONAL_VARIABLES, kept as a sensitivity analysis.

The speed limit (limite_30) is left out of the model; it can be added back for a
sensitivity analysis with variables=SENSITIVITY_VARIABLES.

Standard errors are sandwich (HC0) errors, so that fractional counts are treated
as a quasi-likelihood fit. Empirical Bayes lives in rates/eb.py.
"""
import json
import math
import warnings
from dataclasses import asdict, dataclass
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import statsmodels.api as sm

DUMMIES = ('principal', 'conexion', 'calmada')
BINARIES = ('oneway', 'carril_bici')
LENGTH = 'longitud_km'
LENGTH_TERM = 'log_longitud'
PROPORTIONAL_VARIABLES = DUMMIES + BINARIES
VARIABLES = PROPORTIONAL_VARIABLES + (LENGTH_TERM,)
SENSITIVITY_VARIABLES = VARIABLES + ('limite_30',)
LENGTH_ONLY = (LENGTH_TERM,)
ROAD_TYPES = DUMMIES + ('local',)
# Order in which variables are removed if a model does not converge.
REMOVAL_ORDER = ('limite_30', 'carril_bici', 'oneway', 'semaforo', 'ramas_4mas', 'calmada', 'conexion', 'principal')
DEFAULT_MODELS = Path(__file__).resolve().parents[1] / 'outputs' / 'rates' / 'spf_models.json'


def design_value(features, variable):
    if variable == LENGTH_TERM:
        if not features[LENGTH] > 0:
            raise ValueError(LENGTH + ' must be positive')
        return math.log(features[LENGTH])
    if variable in DUMMIES:
        return float(features['tipo_via'] == variable)
    value = features[variable]
    if value not in (0, 1):
        raise ValueError(variable + ' must be 0 or 1')
    return float(value)


@dataclass
class SPFModel:
    group: str
    years: int
    variables: list
    coefficients: dict  # name -> {beta, se, p}
    k: float
    n: int
    events: float
    converged: bool
    decisions: list
    log_likelihood: float = None

    def rate(self, features):
        """Expected accidents per km and year: mu / (longitud_km x years)."""
        if features['tipo_via'] not in ROAD_TYPES:
            raise ValueError('No SPF for road type: ' + str(features['tipo_via']))
        eta = self.coefficients['const']['beta']
        for variable in self.variables:
            eta += self.coefficients[variable]['beta'] * design_value(features, variable)
        # With the length term, exp(eta) is accidents per corridor and year.
        return math.exp(eta) / features[LENGTH] if LENGTH_TERM in self.variables else math.exp(eta)

    def predict_mu(self, features):
        """Expected accidents over the period for one stretch.

        features: tipo_via, oneway, carril_bici, longitud_km (plus limite_30 for a
        sensitivity model that includes it) and, optionally, years (default: the number of years used in the fit).
        """
        km = features[LENGTH]
        years = features.get('years', self.years)
        if km is None or not math.isfinite(km) or km < 0 or years <= 0:
            raise ValueError('longitud_km must be non-negative and years positive')
        return km * years * self.rate(features)


def _usable_variables(rows, y, group, decisions, candidates, noun):
    """Drop dummies and indicators that cannot be estimated in this model."""
    variables = []
    for variable in candidates:
        if variable == LENGTH_TERM:
            variables.append(variable)
            continue
        column = np.array([design_value(r, variable) for r in rows])
        if column.sum() == 0:
            reason = f'ningún {noun} con valor 1'
        elif column.sum() == len(column):
            reason = 'todos los ' + ('cruces' if noun == 'cruce' else 'corredores') + ' con valor 1'
        elif y[column == 1].sum() == 0:
            reason = 'ningún accidente en los ' + ('cruces' if noun == 'cruce' else 'corredores') + ' con valor 1'
        else:
            variables.append(variable)
            continue
        decisions.append(f'{group}: se quita {variable} ({reason})')
    return variables


def _try_fit(y, x, offset):
    """Fitted result, or None when no optimiser reaches a usable solution."""
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        try:
            poisson = sm.Poisson(y, x, offset=offset).fit(method='newton', maxiter=200, disp=0, cov_type='HC0')
            mu = np.exp(x @ poisson.params + offset)
            # Score of the NB2 likelihood at k = 0. Without overdispersion its maximum is that boundary,
            # which the NB optimisers cannot reach: the model is then the Poisson one with k = 0.
            if ((y - mu) ** 2 - y).sum() <= 0:
                if not (poisson.mle_retvals.get('converged') and np.all(np.isfinite(poisson.bse))):
                    return None
                return SimpleNamespace(params=np.append(poisson.params, 0.0), bse=np.append(poisson.bse, 0.0),
                                       pvalues=np.append(poisson.pvalues, 1.0), llf=poisson.llf)
            start = np.append(poisson.params, 1.0)
            model = sm.NegativeBinomial(y, x, loglike_method='nb2', offset=offset)
            for method in ('bfgs', 'nm'):
                first = model.fit(start_params=start, method=method, maxiter=2000, disp=0, skip_hessian=True)
                result = model.fit(start_params=first.params, method='newton', maxiter=200, disp=0,
                                   cov_type='HC0')
                if (result.mle_retvals.get('converged') and np.all(np.isfinite(result.params))
                        and np.all(np.isfinite(result.bse)) and result.params[-1] > 0):
                    return result
        except (np.linalg.LinAlgError, ValueError, FloatingPointError):
            return None
    return None


def fit_spf(rows, counts, group, years, variables=VARIABLES, exposure=None, noun='corredor'):
    """rows: feature dicts with tipo_via; counts: mass per row over the period.

    exposure: one positive value per row; by default years if the model has the length term,
    else longitud_km x years (corridors).
    """
    y = np.asarray([float(c) for c in counts])
    if len(rows) != len(y) or not len(rows) or y.sum() <= 0 or (y < 0).any():
        raise ValueError('Rows and non-negative counts with some accidents are required')
    if any(r['tipo_via'] not in ROAD_TYPES for r in rows):
        raise ValueError('Rows of other road types must be excluded before fitting')
    if exposure is None:
        # The length term carries the length; otherwise the length is a fixed offset.
        exposure = [years] * len(rows) if LENGTH_TERM in variables else [r[LENGTH] * years for r in rows]
    offset = np.log(exposure)
    decisions = []
    variables = _usable_variables(rows, y, group, decisions, variables, noun)
    while True:
        x = np.column_stack([np.ones(len(rows))] + [[design_value(r, v) for r in rows] for v in variables])
        result = None
        if np.linalg.matrix_rank(x) == x.shape[1]:
            result = _try_fit(y, x, offset)
        removable = [v for v in REMOVAL_ORDER if v in variables]
        if result is not None or not removable:
            break
        removed = removable[0]
        variables.remove(removed)
        decisions.append(f'{group}: se quita {removed} (el ajuste no converge o la matriz es singular)')
    if result is None:
        return SPFModel(group, years, variables, {}, float('nan'), len(rows), float(y.sum()), False,
                        decisions + [f'{group}: el modelo no converge ni sin covariables'])
    coefficients = {
        name: dict(beta=float(result.params[i]), se=float(result.bse[i]), p=float(result.pvalues[i]))
        for i, name in enumerate(['const'] + variables + ['alpha'])
    }
    if coefficients['alpha']['beta'] == 0:
        decisions.append(f'{group}: sin sobredispersión, k = 0 (modelo de Poisson; error y p-valor de k no definidos)')
    k = coefficients.pop('alpha')
    coefficients['alpha'] = k
    return SPFModel(group, years, variables, coefficients, k['beta'], len(rows), float(y.sum()), True,
                    decisions, float(result.llf))


def length_elasticity(model):
    """beta of log(longitud_km) with its HC0 95 % interval, or None if the model has no length term."""
    if not model.converged or LENGTH_TERM not in model.coefficients:
        return None
    c = model.coefficients[LENGTH_TERM]
    low, high = c['beta'] - 1.959963984540054 * c['se'], c['beta'] + 1.959963984540054 * c['se']
    return dict(beta=c['beta'], se=c['se'], low=low, high=high, contains_one=bool(low <= 1 <= high))


def save_models(models, path):
    Path(path).write_text(json.dumps({g: asdict(m) for g, m in models.items()}, ensure_ascii=False,
                                     indent=2, allow_nan=False), encoding='utf-8')


def load_models(path=DEFAULT_MODELS):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError('Fitted SPF not found; run rates/run_spf.py first')
    return {g: SPFModel(**m) for g, m in json.loads(path.read_text(encoding='utf-8')).items()}


def predict_mu(features, group, models=None):
    """Expected accidents of one stretch for 'motorised', 'cycling' or 'pedestrian'."""
    return (models or load_models())[group].predict_mu(features)
