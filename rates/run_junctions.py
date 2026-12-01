"""Fit the intersection SPFs, apply empirical Bayes and write coefficients, RateBundles and the report.

    python -B rates/run_junctions.py
"""
import argparse
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import json  # noqa: E402

import numpy as np  # noqa: E402

from rates.counts import CASCADE, GROUPS, YEARS, corridor_counts as unit_counts, load_weights  # noqa: E402
from rates.eb import empirical_bayes  # noqa: E402
from rates.junctions import CLASS_ORDER, SIGNAL_RADIUS_M, VARIABLES, junction_features, load_segments  # noqa: E402
from rates.run_spf import CASCADE_WEIGHTS, DATA, MODE, OUT, read, table, write_csv  # noqa: E402
from rates.spf import fit_spf, save_models  # noqa: E402
from src.arc_routing.rate_integration import NODE_UNITS  # noqa: E402
from src.arc_routing.rate_interface import RateBundle  # noqa: E402

EXCLUDED_REASON = 'ramas_2_o_menos'


def observed(counts, unit, group):
    return sum((counts.get((unit, year, group), Fraction()) for year in YEARS), Fraction())


def fit_junctions(rows, counts, group, years=len(YEARS)):
    """SPF on the fitted rows; exposure is the number of years."""
    return fit_spf(rows, counts, group, years, VARIABLES, exposure=[years] * len(rows), noun='cruce')


def junction_rates(model, features, counts):
    """{unit: (rate per year, kind, EBEstimate or None)} for every intersection."""
    result = {}
    for row in features:
        if row['exclusion']:
            # Predicted as a three-branch junction of its own class.
            result[row['unit']] = (model.rate(dict(row, ramas_4mas=0)), 'predicted', None)
        else:
            e = empirical_bayes(model.rate(row), observed(counts, row['unit'], model.group), model.years, model.k)
            result[row['unit']] = (e.rate, 'estimated', e)
    return result


def junction_bundle(model, features, source, rates, status='validated'):
    reasons = {r['unit']: r['exclusion'] for r in features}
    records = {}
    for unit, (rate, kind, e) in rates.items():
        if e is None:
            provenance = (f'SPF NB2 de cruces {model.group} como cruce de 3 ramas; asignacion={source}; '
                          f'fuera del ajuste: {reasons[unit]}; sin Bayes empirico')
        else:
            provenance = (f'EB con SPF NB2 de cruces {model.group}; asignacion={source}; '
                          f'mu={e.mu:.6g}; N={e.observed:.6g}; w={e.w:.6g}; k={e.k:.6g}')
        records[unit] = dict(mean=rate, kind=kind, provenance=provenance)
    return dict(schema='vehicles-rates-1', group=model.group, years=list(YEARS),
                source=f'Bayes empirico sobre SPF de cruces (reference-inputs-v1, {source})',
                representation='eb_nb2_intersection', units=NODE_UNITS, intersection_units=NODE_UNITS,
                status=status, intersections=records)


def coefficient_table(model):
    return table(['término', 'coeficiente', 'error', 'p-valor', 'exp(coef)'],
                 [[name, f"{c['beta']:.4f}", f"{c['se']:.4f}", f"{c['p']:.3g}",
                   '-' if name == 'alpha' else f"{np.exp(c['beta']):.3f}"]
                  for name, c in model.coefficients.items()])


def model_lines(model):
    if not model.converged:
        return [f'n = {model.n} cruces; accidentes = {model.events:.1f}; converge: NO']
    return [f'n = {model.n} cruces; accidentes = {model.events:.1f}; converge: sí; k = {model.k:.4f}; '
            f'log-verosimilitud = {model.log_likelihood:.1f}', '', coefficient_table(model)]


def report(features, counts, models, rates, source, sensitivity, alternative):
    fitted = [r for r in features if not r['exclusion']]
    excluded = [r for r in features if r['exclusion']]
    of_class = lambda rows, c: [r for r in rows if r['tipo_via'] == c]
    share = lambda part, whole: f'{100 * part / whole:.1f}' if whole else '-'
    mass = lambda g, ids, year=None: float(sum((v for (u, y, group), v in counts.items()
                                                if group == g and u in ids and (year is None or y == year)), Fraction()))
    ids = {r['unit'] for r in features}
    fitted_ids = {r['unit'] for r in fitted}
    excluded_ids = ids - fitted_ids
    branches = Counter(r['ramas'] for r in features)
    ends = Counter(r['ramas_extremos'] for r in features)

    parts = ['# Cruces: SPF y Bayes empírico', '',
             f'Datos: reference-inputs-v1. Periodo 2024–2025 (2023 aplazado). Asignación: {source}.', '',
             '## Aviso principal: cómo se cuentan las ramas', '',
             'Siguiendo el encargo, las ramas son **vías de OSM distintas** (way) con un extremo en el nodo. Una calle '
             'que atraviesa el cruce es una sola vía, así que un cruce en cruz de dos calles pasantes cuenta como 2 '
             f'ramas y queda fuera del ajuste. Resultado: {len(excluded)} de {len(features)} cruces '
             f'({share(len(excluded), len(features))} %) quedan fuera. Contando **extremos de tramo** serían '
             f'{sum(n for k, n in ends.items() if k <= 2)}. Ver "Sensibilidad" al final. Conviene revisarlo antes de '
             'usar estas tasas.', '']
    for g in GROUPS:
        parts.append(f'- {g}: los excluidos reúnen {mass(g, excluded_ids):.1f} de {mass(g, ids):.1f} accidentes '
                     f'de cruce ({share(mass(g, excluded_ids), mass(g, ids))} %); su tasa no usa esos conteos.')

    parts += ['', '## Cruces por ramas y clase máxima', '',
              table(['clase', '2 o menos', '3', '4 o más', 'total'],
                    [[c, sum(r['ramas'] <= 2 for r in of_class(features, c)),
                      sum(r['ramas'] == 3 for r in of_class(features, c)),
                      sum(r['ramas'] >= 4 for r in of_class(features, c)), len(of_class(features, c))]
                     for c in CLASS_ORDER]
                    + [['total', sum(r['ramas'] <= 2 for r in features), branches[3],
                        sum(r['ramas'] >= 4 for r in features), len(features)]]),
              '', '## Excluidos del ajuste', '',
              f'{len(excluded)} cruces con 2 ramas o menos. Lista completa: `cruces_excluidos.csv`. Reciben la '
              'predicción del SPF como si tuvieran 3 ramas (kind "predicted").',
              '', '## Semáforo y rotondas', '',
              table(['clase', '% con semáforo (todos)', '% con semáforo (ajuste)'],
                    [[c, share(sum(r['semaforo'] for r in of_class(features, c)), len(of_class(features, c))),
                      share(sum(r['semaforo'] for r in of_class(fitted, c)), len(of_class(fitted, c)))]
                     for c in CLASS_ORDER]),
              '', f'Cruces con alguna rama junction=roundabout: {sum(r["rotonda"] for r in features)} '
              f'(en el ajuste: {sum(r["rotonda"] for r in fitted)}). No es variable del modelo.',
              '', '## Accidentes de cruce por grupo y año', '',
              table(['grupo', 'año', 'en cruces', 'en el ajuste', 'en excluidos'],
                    [[g, y, f'{mass(g, ids, y):.1f}', f'{mass(g, fitted_ids, y):.1f}',
                      f'{mass(g, excluded_ids, y):.1f}'] for g in GROUPS for y in YEARS]),
              '', 'Los grupos se solapan y no se suman.',
              '', '## Modelos (binomial negativa NB2)', '',
              'log μ = log(2) + β0 + ramas_4mas + clase máxima (referencia local) + semáforo. 3 ramas es la '
              'referencia. Errores robustos HC0. Tasas en accidentes por cruce y año.']
    for g, model in models.items():
        parts += ['', f'### {g}', ''] + model_lines(model)

    parts += ['', '## Tasas EB (accidentes por cruce y año, cruces del ajuste)', '']
    rows = []
    for g in rates:
        for c in CLASS_ORDER:
            values = [rates[g][r['unit']][0] for r in of_class(fitted, c)]
            if values:
                weights = [rates[g][r['unit']][2].w for r in of_class(fitted, c)]
                rows.append([g, c, len(values)] + [f'{np.percentile(values, p):.3f}' for p in (50, 90, 99)]
                            + [f'{np.mean(weights):.3f}'])
    parts.append(table(['grupo', 'clase', 'cruces', 'mediana', 'p90', 'p99', 'w medio'], rows))

    decisions = [d for m in models.values() for d in m.decisions] or ['No se ha quitado ninguna variable.']
    parts += ['', '## Decisiones automáticas', ''] + ['- ' + d for d in decisions + [
        'Ramas: vías distintas con highway de calzada (grupos de corredores) y un extremo de tramo en el nodo.',
        'Clase máxima: principal > conexion > local > calmada entre esas ramas.',
        f'Semáforo: algún tramo con crossing=traffic_signals a {SIGNAL_RADIUS_M:.0f} m o menos del nodo (EPSG:25831).',
        'Cruces con 0 accidentes: entran en el ajuste.',
        'Cruces con 2 ramas o menos: predicción como cruce de 3 ramas, sin Bayes empírico.',
        'RateBundle con status "validated" (etiqueta del formato; la adopción científica sigue pendiente de D1–D3). '
        'combined_objective no se implementa.',
        'No se suman estas tasas a las de corredor: los metros y accidentes de los corredores de longitud cero '
        'siguen pendientes de acordar.']]

    parts += ['', '## Sensibilidad: ramas contadas como extremos de tramo', '',
              f'Cruces en el ajuste: {sum(not r["exclusion"] for r in alternative)} (frente a {len(fitted)}). '
              'Solo informativo: no genera tasas.']
    for g, model in sensitivity.items():
        parts += ['', f'### {g}', ''] + model_lines(model)
        parts += ['', *['- ' + d for d in model.decisions]]
    return '\n'.join(parts) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--cascade', type=Path, default=CASCADE_WEIGHTS)
    parser.add_argument('--out', type=Path, default=OUT)
    args = parser.parse_args()

    units = [f['properties'] for f in read(args.data / 'support' / 'units.geojson')['features']]
    segments = load_segments(read(args.data / 'support' / 'segments.geojson')['features'])
    all_events = read(args.data / 'events_enriched.json')
    events = [e for e in all_events if int(e['year']) in YEARS]
    features = junction_features(units, segments)
    alternative = junction_features(units, segments, branch_key='ramas_extremos')
    source, weights = load_weights(all_events, args.cascade)
    weights = {e['event_id']: weights[e['event_id']] for e in events}
    counts = unit_counts(events, weights, [r['unit'] for r in features])
    status = 'validated' if source == CASCADE else 'synthetic_test'

    def fit_all(table_rows):
        fitted = [r for r in table_rows if not r['exclusion']]
        return {g: fit_junctions(fitted, [observed(counts, r['unit'], g) for r in fitted], g) for g in GROUPS}

    models, sensitivity = fit_all(features), fit_all(alternative)

    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / 'cruces_variables.csv', features)
    write_csv(args.out / 'cruces_excluidos.csv',
              [r for r in features if r['exclusion']] or [dict.fromkeys(features[0], '')])
    write_csv(args.out / 'conteos_cruce.csv',
              [dict(unit=u, year=y, group=g, weighted_events=float(v)) for (u, y, g), v in sorted(counts.items())])
    save_models({g: m for g, m in models.items() if m.converged}, args.out / 'spf_models_cruces.json')
    rates = {}
    for group, model in models.items():
        path = args.out / f'rate_bundle_cruces_{group}.json'
        if not model.converged:
            path.unlink(missing_ok=True)
            continue
        rates[group] = junction_rates(model, features, counts)
        bundle = junction_bundle(model, features, source, rates[group], status)
        RateBundle.parse(bundle, mode=MODE[group], years=list(YEARS), allow_test_fixture=status != 'validated')
        path.write_text(json.dumps(bundle, ensure_ascii=False, allow_nan=False), encoding='utf-8')
    (args.out / 'INFORME_CRUCES.md').write_text(
        report(features, counts, models, rates, source, sensitivity, alternative), encoding='utf-8')
    for group, model in models.items():
        print(group, 'converged' if model.converged else 'NOT CONVERGED', 'k=%.4f' % model.k, 'n=%d' % model.n,
              'events=%.1f' % model.events, '; '.join(model.decisions))
    print('excluded:', sum(bool(r['exclusion']) for r in features), 'of', len(features), '| bundles:', status)
    return 0 if all(m.converged for m in models.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
