"""Quick out-of-sample validation of the corridor and intersection rates.

    python -B rates/validation.py

a) temporal: fit on 2024, predict 2025; b) spatial: 5 folds of 500 m blocks;
c) calibration of the full model by deciles of predicted mean.

Main metric: mean negative binomial log-likelihood per unit (higher is better);
also mean absolute error. Observed mass may be fractional, so the likelihood is a
quasi-likelihood. Differences come with a naive paired interval that ignores
spatial correlation.
"""
import argparse
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402
from scipy.special import gammaln  # noqa: E402
from shapely.geometry import shape  # noqa: E402

from rates.counts import GROUPS, YEARS, corridor_counts as unit_counts, load_weights  # noqa: E402
from rates.eb import empirical_bayes  # noqa: E402
from rates.features import corridor_features  # noqa: E402
from rates.junctions import VARIABLES as JUNCTION_VARIABLES, group_counts, load_segments, physical_junctions, projector  # noqa: E402
from rates.run_spf import CASCADE_WEIGHTS, DATA, OUT, read, table, write_csv  # noqa: E402
from rates.final_report import write_final_report  # noqa: E402
from rates.lengths import load_overlaps  # noqa: E402
from rates.spf import LENGTH_ONLY, LENGTH_TERM, PROPORTIONAL_VARIABLES, fit_spf  # noqa: E402
from rates.spf import VARIABLES as CORRIDOR_VARIABLES  # noqa: E402

BLOCK_M = 500.0
FOLDS = 5
# Minimum assigned accidents, in both the fitting and the predicted data, to report a test.
MIN_EVENTS = 30.0
# A raw count of zero has no likelihood; it is raised to this mean (and to the second value as a check).
FLOORS = (0.01, 0.5)
UNIT_NAMES = {'corredor': 'corredores', 'cruce': 'cruces'}


def nb_loglik(y, mu, k):
    """NB2 log-probability per observation (Poisson when k is 0); y may be fractional."""
    y, mu = np.asarray(y, float), np.asarray(mu, float)
    if (mu <= 0).any() or (y < 0).any() or k < 0:
        raise ValueError('Positive means and non-negative counts and k are required')
    if k < 1e-8:
        return y * np.log(mu) - mu - gammaln(y + 1)
    r = 1.0 / k
    return (gammaln(y + r) - gammaln(r) - gammaln(y + 1)
            + r * np.log(r / (r + mu)) + y * np.log(mu / (r + mu)))


def mean_absolute_error(y, mu):
    return float(np.mean(np.abs(np.asarray(y, float) - np.asarray(mu, float))))


def compare(a, b):
    """Mean difference of per-unit log-likelihoods (a - b), 95 % half-width and verdict for a."""
    d = np.asarray(a) - np.asarray(b)
    mean = float(d.mean())
    half = float(1.96 * d.std(ddof=1) / math.sqrt(len(d))) if len(d) > 1 else float('nan')
    verdict = 'gana' if mean - half > 0 else 'pierde' if mean + half < 0 else 'no distinguible'
    return dict(diferencia=mean, ic95=half, veredicto=verdict)


def spatial_folds(points, block=BLOCK_M, folds=FOLDS):
    """Fold of each point: whole blocks, largest first, into the fold with fewest units."""
    blocks = {}
    for i, (x, y) in enumerate(points):
        blocks.setdefault((math.floor(x / block), math.floor(y / block)), []).append(i)
    if len(blocks) < folds:
        raise ValueError('Fewer blocks than folds')
    size = [0] * folds
    result = [None] * len(points)
    for key in sorted(blocks, key=lambda b: (-len(blocks[b]), b)):
        fold = size.index(min(size))
        size[fold] += len(blocks[key])
        for i in blocks[key]:
            result[i] = fold
    return result


def deciles(mu, observed, parts=10):
    """Predicted and observed totals by equal-sized groups of increasing predicted mean."""
    mu, observed = np.asarray(mu, float), np.asarray(observed, float)
    order = np.argsort(mu, kind='stable')
    return [dict(decil=i + 1, unidades=len(g), predicho=float(mu[g].sum()), observado=float(observed[g].sum()))
            for i, g in enumerate(np.array_split(order, parts))]


class Dataset:
    """Fitted units of one kind: features, yearly exposure, positions and counts by group and year."""

    def __init__(self, kind, rows, exposure, points, counts, variables, alternatives=None):
        self.kind, self.rows, self.variables, self.points = kind, rows, variables, points
        # Extra models to compare with the main one: {name: variables}.
        self.alternatives = alternatives or {}
        self.exposure = np.asarray(exposure, float)  # per year
        self.counts = counts

    def y(self, group, years):
        return np.array([float(sum((self.counts.get((r['unit'], year, group), Fraction()) for year in years),
                                   Fraction())) for r in self.rows])

    def fit(self, group, y, years, variables, index=None):
        index = range(len(self.rows)) if index is None else index
        # With the length term the length is in the model; otherwise it is a fixed offset.
        exposure = [years] * len(index) if LENGTH_TERM in variables else [years * self.exposure[i] for i in index]
        return fit_spf([self.rows[i] for i in index], [y[i] for i in index], group, years, variables,
                       exposure=exposure, noun=self.kind)

    def rates(self, model, index=None):
        index = range(len(self.rows)) if index is None else index
        return np.array([model.rate(self.rows[i]) for i in index])


def temporal(data, group):
    """Fit on the first year, predict the second."""
    first, second = YEARS
    y0, y1 = data.y(group, [first]), data.y(group, [second])
    if min(y0.sum(), y1.sum()) < MIN_EVENTS:
        return None, f'accidentes insuficientes ({y0.sum():.1f} en {first}, {y1.sum():.1f} en {second})'
    spf = data.fit(group, y0, 1, data.variables)
    null = data.fit(group, y0, 1, ())
    alts = {name: data.fit(group, y0, 1, variables) for name, variables in data.alternatives.items()}
    if not (spf.converged and null.converged and all(m.converged for m in alts.values())):
        return None, 'el ajuste de 2024 no converge'
    rate = data.rates(spf)
    mu = rate * data.exposure
    mu_null = data.rates(null) * data.exposure
    eb = np.array([empirical_bayes(r, n, e, spf.k).expected for r, n, e in zip(rate, y0, data.exposure)])
    predictions = {'SPF 2024': (mu, spf.k), 'nulo': (mu_null, null.k), 'EB 2024': (eb, spf.k),
                   'conteo 2024': (np.maximum(y0, FLOORS[0]), spf.k),
                   f'conteo 2024 (suelo {FLOORS[1]})': (np.maximum(y0, FLOORS[1]), spf.k)}
    for name, m in alts.items():
        predictions[f'{name} 2024'] = (data.rates(m) * data.exposure, m.k)
    # The error of the raw count needs no floor.
    errors = {name: y0 if name.startswith('conteo') else m for name, (m, _) in predictions.items()}
    scores = {name: nb_loglik(y1, m, k) for name, (m, k) in predictions.items()}
    metrics = [dict(prueba='temporal', modelo=name, unidades=len(y1), accidentes=float(y1.sum()),
                    loglik_media=float(scores[name].mean()), mae=mean_absolute_error(y1, errors[name]),
                    total_predicho=float(errors[name].sum())) for name in predictions]
    pairs = [('SPF 2024', 'nulo'), ('EB 2024', 'conteo 2024'), ('EB 2024', f'conteo 2024 (suelo {FLOORS[1]})'),
             ('EB 2024', 'SPF 2024')] + [('SPF 2024', f'{name} 2024') for name in alts]
    comparisons = [dict(prueba='temporal', a=a, b=b, **compare(scores[a], scores[b]),
                        mae_a=mean_absolute_error(y1, errors[a]), mae_b=mean_absolute_error(y1, errors[b]))
                   for a, b in pairs]
    notes = [dict(prueba='temporal (ajuste 2024)', nota=d) for d in spf.decisions]
    notes += [dict(prueba=f'temporal ({name}, ajuste 2024)', nota=d) for name, m in alts.items() for d in m.decisions]
    return dict(metrics=metrics, comparisons=comparisons, notes=notes), None


def spatial(data, group, folds):
    """Leave one fold of blocks out; both years."""
    y = data.y(group, YEARS)
    if y.sum() < MIN_EVENTS:
        return None, f'accidentes insuficientes ({y.sum():.1f})'
    folds = np.asarray(folds)
    n = len(y)
    mu, mu_null, ll, ll_null = (np.zeros(n) for _ in range(4))
    alt_mu = {name: np.zeros(n) for name in data.alternatives}
    alt_ll = {name: np.zeros(n) for name in data.alternatives}
    detail, notes = [], []
    for fold in range(FOLDS):
        test, train = np.flatnonzero(folds == fold), np.flatnonzero(folds != fold)
        spf = data.fit(group, y, len(YEARS), data.variables, train)
        null = data.fit(group, y, len(YEARS), (), train)
        alts = {name: data.fit(group, y, len(YEARS), variables, train) for name, variables in data.alternatives.items()}
        if not (spf.converged and null.converged and all(m.converged for m in alts.values())):
            return None, f'el ajuste sin el pliegue {fold + 1} no converge'
        for name, m in alts.items():
            alt_mu[name][test] = data.rates(m, test) * data.exposure[test] * len(YEARS)
            alt_ll[name][test] = nb_loglik(y[test], alt_mu[name][test], m.k)
        notes += [dict(prueba=f'espacial (sin pliegue {fold + 1})', nota=d) for d in spf.decisions]
        mu[test] = data.rates(spf, test) * data.exposure[test] * len(YEARS)
        mu_null[test] = data.rates(null, test) * data.exposure[test] * len(YEARS)
        ll[test] = nb_loglik(y[test], mu[test], spf.k)
        ll_null[test] = nb_loglik(y[test], mu_null[test], null.k)
        detail.append(dict(pliegue=fold + 1, unidades=len(test), accidentes=float(y[test].sum()),
                           loglik_spf=float(ll[test].mean()), loglik_nulo=float(ll_null[test].mean()),
                           variables=' '.join(spf.variables)))
    metrics = [dict(prueba='espacial', modelo=name, unidades=n, accidentes=float(y.sum()),
                    loglik_media=float(score.mean()), mae=mean_absolute_error(y, m), total_predicho=float(m.sum()))
               for name, m, score in [('SPF', mu, ll), ('nulo', mu_null, ll_null)]
               + [(name, alt_mu[name], alt_ll[name]) for name in alt_mu]]
    comparisons = [dict(prueba='espacial', a='SPF', b='nulo', **compare(ll, ll_null),
                        mae_a=mean_absolute_error(y, mu), mae_b=mean_absolute_error(y, mu_null))]
    comparisons += [dict(prueba='espacial', a='SPF', b=name, **compare(ll, alt_ll[name]),
                         mae_a=mean_absolute_error(y, mu), mae_b=mean_absolute_error(y, alt_mu[name])) for name in alt_mu]
    return dict(metrics=metrics, comparisons=comparisons, folds=detail, notes=notes), None


def calibration(data, group, variables=None):
    y = data.y(group, YEARS)
    model = data.fit(group, y, len(YEARS), data.variables if variables is None else variables)
    if y.sum() < MIN_EVENTS or not model.converged:
        return None, 'sin ajuste completo'
    mu = data.rates(model) * data.exposure * len(YEARS)
    return deciles(mu, y), None


def calibration_by_length(data, group, variables, model_name, parts=5):
    """Observed and predicted totals by quintile of length (1 = the shortest corridors)."""
    y = data.y(group, YEARS)
    model = data.fit(group, y, len(YEARS), variables)
    if y.sum() < MIN_EVENTS or not model.converged:
        return []
    mu = data.rates(model) * data.exposure * len(YEARS)
    order = np.argsort(data.exposure, kind='stable')
    return [dict(modelo=model_name, quintil=i + 1, unidades=len(g), longitud_media_m=float(data.exposure[g].mean() * 1000),
                 predicho=float(mu[g].sum()), observado=float(y[g].sum()))
            for i, g in enumerate(np.array_split(order, parts))]


def load_datasets(data_dir=DATA, cascade=CASCADE_WEIGHTS):
    support = Path(data_dir) / 'support'
    unit_features = read(support / 'units.geojson')['features']
    segment_features = read(support / 'segments.geojson')['features']
    units = [f['properties'] for f in unit_features]
    all_events = read(Path(data_dir) / 'events_enriched.json')
    events = [e for e in all_events if int(e['year']) in YEARS]
    source, weights = load_weights(all_events, cascade)
    weights = {e['event_id']: weights[e['event_id']] for e in events}
    counts = unit_counts(events, weights, [u['id'] for u in units])

    corridors = [r for r in corridor_features(units, {f['properties']['id']: f['properties']['tags']
                                                      for f in segment_features},
                                              read(support / 'relations.json'), load_overlaps(support, read))
                 if not r['exclusion']]
    project = projector()
    centroid = {}
    for feature in unit_features:
        geometry = shape(feature['geometry'])
        if not geometry.is_empty:
            centroid[feature['properties']['id']] = project(geometry.centroid.x, geometry.centroid.y)
    missing = [r['unit'] for r in corridors if r['unit'] not in centroid]
    if missing:
        raise ValueError('Fitted corridors without geometry: ' + ', '.join(missing[:5]))
    # Intersections are validated as physical intersections: accidents summed over their J- units.
    _, physical = physical_junctions(units, load_segments(segment_features))
    junction_counts = group_counts(counts, physical)
    junctions = [g for g in physical if not g['exclusion']]
    return source, [
        Dataset('corredor', corridors, [r['longitud_km'] for r in corridors],
                [centroid[r['unit']] for r in corridors], counts, CORRIDOR_VARIABLES,
                {'SPF offset fijo': PROPORTIONAL_VARIABLES, 'solo longitud': LENGTH_ONLY}),
        Dataset('cruce', junctions, [1.0] * len(junctions), [(r['x'], r['y']) for r in junctions], junction_counts,
                JUNCTION_VARIABLES),
    ]


def validate(datasets):
    out = dict(metrics=[], comparisons=[], folds=[], calibration=[], calibration_fixed=[], calibration_length=[],
               skipped=[], notes=[])
    for data in datasets:
        folds = spatial_folds(data.points)
        for group in GROUPS:
            tag = dict(unidad=UNIT_NAMES[data.kind], grupo=group)
            for name, (result, reason) in (('temporal', temporal(data, group)),
                                           ('espacial', spatial(data, group, folds))):
                if result is None:
                    out['skipped'].append(dict(tag, prueba=name, motivo=reason))
                    continue
                for key in ('metrics', 'comparisons', 'folds', 'notes'):
                    out[key] += [dict(tag, **row) for row in result.get(key, [])]
            bins, reason = calibration(data, group)
            if bins is None:
                out['skipped'].append(dict(tag, prueba='calibración', motivo=reason))
            else:
                out['calibration'] += [dict(tag, **row) for row in bins]
            if 'SPF offset fijo' in data.alternatives:
                fixed, _ = calibration(data, group, data.alternatives['SPF offset fijo'])
                out['calibration_fixed'] += [dict(tag, **row) for row in fixed or []]
                for name, variables in (('libre', data.variables), ('offset fijo', data.alternatives['SPF offset fijo'])):
                    out['calibration_length'] += [dict(tag, **row) for row in
                                                  calibration_by_length(data, group, variables, name)]
    return out


def calibration_summary(rows):
    """Per unit kind and group: total ratio and the worst decile ratios."""
    result = {}
    for row in rows:
        result.setdefault((row['unidad'], row['grupo']), []).append(row)
    summary = []
    for (unit, group), bins in result.items():
        predicted = sum(b['predicho'] for b in bins)
        observed = sum(b['observado'] for b in bins)
        ratios = [b['observado'] / b['predicho'] for b in bins]
        summary.append(dict(unidad=unit, grupo=group, predicho=predicted, observado=observed,
                            ratio=observed / predicted, minimo=min(ratios), maximo=max(ratios),
                            ultimo=ratios[-1]))
    return summary


def conclusion(result):
    comparisons = result['comparisons']

    def tally(a, b):
        rows = [c for c in comparisons if c['a'].startswith(a) and c['b'] == b]
        counts = {v: sum(c['veredicto'] == v for c in rows) for v in ('gana', 'no distinguible', 'pierde')}
        text = ', '.join(f'{k} en {n}' for k, n in counts.items() if n)
        better_mae = sum(c['mae_a'] < c['mae_b'] for c in rows)
        return f'{text} de {len(rows)} pruebas (log-verosimilitud); menor error absoluto en {better_mae} de {len(rows)}'

    floor = f'conteo 2024 (suelo {FLOORS[1]})'
    summary = calibration_summary(result['calibration'])
    versus = [c for c in comparisons if c['unidad'] == 'corredores' and 'offset fijo' in c['b']]
    only = [c for c in comparisons if c['unidad'] == 'corredores' and c['b'].startswith('solo longitud')]
    count = lambda rows, v: sum(c['veredicto'] == v for c in rows)
    return [
        f'- Corredores, longitud libre frente a offset fijo: gana en {count(versus, "gana")}, no distinguible en '
        f'{count(versus, "no distinguible")} y pierde en {count(versus, "pierde")} de {len(versus)} pruebas.',
        f'- Corredores, SPF frente a un modelo solo con longitud: gana en {count(only, "gana")} de {len(only)} pruebas.',
        f'- SPF frente al modelo nulo (temporal y espacial): {tally("SPF", "nulo")}.',
        f'- EB frente al conteo bruto de 2024, con suelo {FLOORS[0]}: {tally("EB", "conteo 2024")}.',
        f'- EB frente al conteo bruto de 2024, con suelo {FLOORS[1]}: {tally("EB", floor)}.',
        f'- EB frente al SPF solo (temporal): {tally("EB", "SPF 2024")}.',
        '- Calibración del total (observado/predicho): '
        + '; '.join(f"{s['unidad']} {s['grupo']} {s['ratio']:.2f}" for s in summary) + '.',
    ]


def reading(result):
    """Plain-language answer for D3, worded from the results."""
    comparisons = result['comparisons']
    spf = [c for c in comparisons if c['a'].startswith('SPF') and c['b'] == 'nulo']
    raw = [c for c in comparisons if c['a'].startswith('EB') and c['b'].startswith('conteo')]
    spf_wins = sum(c['veredicto'] == 'gana' for c in spf)
    raw_wins = sum(c['veredicto'] == 'gana' for c in raw)
    raw_mae = sum(c['mae_b'] < c['mae_a'] for c in raw if c['b'] == 'conteo 2024')
    summary = calibration_summary(result['calibration'])
    biased = [s for s in summary if s['unidad'] == 'corredores' and (s['maximo'] > 1.5 or s['minimo'] < 1 / 1.5)]
    versus = [c for c in comparisons if c['unidad'] == 'corredores' and 'offset fijo' in c['b']]
    lines = [
        f'**Lectura.** El SPF supera al modelo nulo en {spf_wins} de {len(spf)} pruebas y el EB supera en '
        f'verosimilitud al conteo bruto en {raw_wins} de {len(raw)} comparaciones ({len(raw) // 2} pruebas temporales, '
        'cada una con dos suelos). '
        f'El conteo bruto tiene menor error absoluto en {raw_mae} de {len(raw) // 2}: casi todas las unidades tienen '
        '0 y el conteo predice 0, así que el EB no gana en toda métrica.',
    ]
    if biased:
        lines.append(
            'En corredores la calibración por deciles falla aunque el total cuadre ('
            + '; '.join(f"{s['grupo']}: observado/predicho entre {s['minimo']:.2f} y {s['maximo']:.2f}" for s in biased)
            + '). Los deciles bajos tienen pocos accidentes. La calibración es la del SPF; no se ha medido la del EB.')
    if versus:
        lines.append('Longitud de los corredores: la longitud libre frente al offset fijo gana en '
                     f"{sum(c['veredicto'] == 'gana' for c in versus)} de {len(versus)} pruebas; detalle en "
                     '`INFORME_CORREDORES_FINAL.md`.')
    if spf_wins == len(spf) and raw_wins == len(raw):
        lines.append(
            'Para D3: hay apoyo para usar SPF + EB como índice candidato en lugar de la historia bruta, pero estas '
            'pruebas solas no bastan para decidir la sustitución del H parcial: no comparan rutas, usan un solo par '
            'de años.')
    else:
        lines.append('Para D3: los resultados no son uniformes; no hay base suficiente para sustituir el H parcial.')
    return lines


def report(source, datasets, result, verdict):
    f3 = lambda v: f'{v:.3f}'
    parts = ['# Validación rápida de las tasas de corredores y cruces', '',
             f'Datos: reference-inputs-v1, 2024–2025, asignación {source}. Solo unidades que entran en el ajuste: '
             + ', '.join(f'{len(d.rows)} {UNIT_NAMES[d.kind]}' for d in datasets) + '.', '',
             'Log-verosimilitud binomial negativa media por unidad (más alta es mejor; con masas fraccionarias es una '
             'cuasi-verosimilitud) y error absoluto medio (MAE, más bajo es mejor). El MAE favorece predicciones '
             'cercanas a cero cuando casi todas las unidades tienen cero.', '',
             'Veredicto de cada comparación: "gana" o "pierde" si el intervalo del 95 % de la diferencia pareada no '
             'contiene 0. El intervalo no tiene en cuenta la correlación espacial, así que es optimista.', '',
             f'El conteo bruto igual a 0 no tiene verosimilitud: se sube a {FLOORS[0]} (y a {FLOORS[1]} como '
             'comprobación). Su MAE usa el conteo sin suelo.', '',
             '## Conclusión para D3', ''] + [line + '\n' for line in reading(result)] + verdict
    for title, test in (('## a) Temporal: ajuste 2024, predicción 2025', 'temporal'),
                        ('## b) Espacial: 5 pliegues de bloques de 500 m', 'espacial')):
        parts += ['', title, '',
                  table(['unidad', 'grupo', 'modelo', 'accidentes', 'predicho', 'log-ver. media', 'MAE'],
                        [[r['unidad'], r['grupo'], r['modelo'], f"{r['accidentes']:.1f}", f"{r['total_predicho']:.1f}",
                          f"{r['loglik_media']:.4f}", f"{r['mae']:.4f}"]
                         for r in result['metrics'] if r['prueba'] == test]),
                  '',
                  table(['unidad', 'grupo', 'comparación', 'diferencia log-ver.', '± 95 %', 'veredicto', 'MAE a / b'],
                        [[c['unidad'], c['grupo'], f"{c['a']} vs {c['b']}", f"{c['diferencia']:+.4f}",
                          f"{c['ic95']:.4f}", c['veredicto'], f"{f3(c['mae_a'])} / {f3(c['mae_b'])}"]
                         for c in result['comparisons'] if c['prueba'] == test])]
    parts += ['', '## c) Calibración del SPF completo', '',
              'Observado/predicho: total, rango entre deciles de μ y decil más alto.', '',
              table(['unidad', 'grupo', 'predicho', 'observado', 'total', 'mín. decil', 'máx. decil', 'decil 10'],
                    [[s['unidad'], s['grupo'], f"{s['predicho']:.1f}", f"{s['observado']:.1f}", f"{s['ratio']:.2f}",
                      f"{s['minimo']:.2f}", f"{s['maximo']:.2f}", f"{s['ultimo']:.2f}"]
                     for s in calibration_summary(result['calibration'])]),
              '', 'Detalle por decil en `validacion/calibracion.csv`; por pliegue en `validacion/pliegues.csv`.',
              '', '## Pruebas no realizadas', '']
    parts += ([f"- {s['unidad']} {s['grupo']} ({s['prueba']}): {s['motivo']}." for s in result['skipped']]
              or [f'Ninguna: todos los grupos superan {MIN_EVENTS:.0f} accidentes y los ajustes convergen.'])
    parts += ['', '## Notas de los ajustes', '']
    parts += ([f"- {n['unidad']} {n['prueba']}: {n['nota']}." for n in result['notes']] or ['Ninguna.'])
    parts += ['', '## Qué no comprueba', '',
              '- No compara rutas ni frentes de Pareto: no dice cuánto cambiarían las soluciones al sustituir el H parcial.',
              '- Un solo par de años (2024 → 2025); 2023 aplazado.',
              '- No incluye los corredores de longitud cero ni los cruces físicos con 2 ramas o menos.',
              '- No valida la asignación en cascada: ambos años usan la misma regla.']
    return '\n'.join(parts) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--cascade', type=Path, default=CASCADE_WEIGHTS)
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()
    source, datasets = load_datasets(args.data, args.cascade)
    result = validate(datasets)
    folder = args.out / 'validacion'
    folder.mkdir(parents=True, exist_ok=True)
    for key, name in (('metrics', 'metricas'), ('comparisons', 'comparaciones'), ('folds', 'pliegues'),
                      ('calibration', 'calibracion'), ('calibration_fixed', 'calibracion_offset_fijo'),
                      ('calibration_length', 'calibracion_longitud'), ('skipped', 'no_realizadas')):
        if result[key]:
            write_csv(folder / (name + '.csv'), result[key])
        else:
            (folder / (name + '.csv')).unlink(missing_ok=True)
    verdict = conclusion(result)
    write_final_report(args.out)
    (args.out / 'VALIDACION.md').write_text(report(source, datasets, result, verdict), encoding='utf-8')
    print('\n'.join(verdict))
    print('skipped:', result['skipped'])
    return 0


if __name__ == '__main__':
    sys.exit(main())
