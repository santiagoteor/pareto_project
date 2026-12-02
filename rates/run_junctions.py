"""Fit the intersection SPFs per physical intersection, apply empirical Bayes and write the RateBundles.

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
from rates.junction_review import reconcile_pairs, review_markdown  # noqa: E402
from rates.junctions import (CLASS_ORDER, GROUP_RADIUS_M, SIGNAL_RADIUS_M, VARIABLES, group_counts,  # noqa: E402
                             junction_features, load_segments, physical_junctions)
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


def junction_bundle(model, features, groups, source, rates, status='validated'):
    """Every J- unit keeps its id and takes the EB rate of its physical intersection (P-)."""
    reasons = {g['unit']: g['exclusion'] for g in groups}
    members = {g['unit']: g['members'] for g in groups}
    records = {}
    for row in features:
        rate, kind, e = rates[row['grupo']]
        tag = f"cruce fisico {row['grupo']} (miembros: {', '.join(members[row['grupo']])})"
        if e is None:
            provenance = (f'SPF NB2 de cruces {model.group} como cruce de 3 ramas; asignacion={source}; {tag}; '
                          f"fuera del ajuste: {reasons[row['grupo']]}; sin Bayes empirico")
        else:
            provenance = (f'EB con SPF NB2 de cruces {model.group}; asignacion={source}; {tag}; '
                          f'mu={e.mu:.6g}; N={e.observed:.6g}; w={e.w:.6g}; k={e.k:.6g}')
        records[row['unit']] = dict(mean=rate, kind=kind, provenance=provenance)
    return dict(schema='vehicles-rates-1', group=model.group, years=list(YEARS),
                source=f'Bayes empirico sobre SPF de cruces fisicos (reference-inputs-v1, {source})',
                representation='eb_nb2_physical_intersection', units=NODE_UNITS, intersection_units=NODE_UNITS,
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


def report(groups, features, counts, models, rates, source, sensitivity, unmerged, area, reconciliation):
    fitted = [r for r in groups if not r['exclusion']]
    excluded = [r for r in groups if r['exclusion']]
    of_class = lambda rows, c: [r for r in rows if r['tipo_via'] == c]
    share = lambda part, whole: f'{100 * part / whole:.1f}' if whole else '-'
    mass = lambda g, ids, year=None: float(sum((v for (u, y, group), v in counts.items()
                                                if group == g and u in ids and (year is None or y == year)), Fraction()))
    ids = {r['unit'] for r in groups}
    excluded_ids = {r['unit'] for r in excluded}
    multi = [g for g in groups if g['n_members'] > 1]
    sizes = Counter(g['n_members'] for g in groups)

    parts = ['# Cruces: SPF y Bayes empírico por cruce físico', '',
             f'Datos: reference-inputs-v1. Periodo 2024–2025 (2023 aplazado). Asignación: {source}.', '',
             '## Cómo se define el cruce', '',
             '- **Ramas:** extremos de tramo de calzada que llegan al nodo; una calle que atraviesa el cruce aporta 2. '
             'Los tramos de vías con `area=yes` (plazas dibujadas como polígono) no cuentan.',
             f'- **Cruce físico (P-):** los nodos de cruce a menos de {GROUP_RADIUS_M:.0f} m que comparten una vía de '
             'calzada y tienen el mismo nivel (layer, level, bridge, tunnel) se agrupan de forma transitiva. Las '
             'unidades J- no cambian de identificador.',
             '- En cada cruce físico se suman los accidentes; las ramas son las del grupo sin los tramos internos '
             'entre sus nodos; la clase es la máxima y hay semáforo si lo hay en algún nodo.', '',
             f'{len(features)} unidades J- forman {len(groups)} cruces físicos: ' +
             ', '.join(f'{n} con {k} nodo(s)' for k, n in sorted(sizes.items())) +
             f'. Agrupan {sum(g["n_members"] for g in multi)} unidades en {len(multi)} grupos. '
             f'Quedan fuera del ajuste {len(excluded)} cruces físicos ({share(len(excluded), len(groups))} %).', '',
             '## Efecto de excluir `area=yes`', '',
             table(['', 'unidades J-'],
                   [['cambian de número de ramas', area['changed']],
                    ['entran en el ajuste', area['enter']], ['salen del ajuste', area['leave']],
                    ['con 2 ramas o menos antes / después', f"{area['excluded_before']} / {area['excluded_after']}"]]),
             '', 'Antes y después se miden por unidad J-, sin agrupar.', '']
    for g in GROUPS:
        parts.append(f'- {g}: los excluidos reúnen {mass(g, excluded_ids):.1f} de {mass(g, ids):.1f} accidentes '
                     f'de cruce ({share(mass(g, excluded_ids), mass(g, ids))} %); su tasa no usa esos conteos.')

    parts += ['', '## Cruces físicos por ramas y clase máxima', '',
              table(['clase', '2 o menos', '3', '4 o más', 'total'],
                    [[c, sum(r['ramas'] <= 2 for r in of_class(groups, c)),
                      sum(r['ramas'] == 3 for r in of_class(groups, c)),
                      sum(r['ramas'] >= 4 for r in of_class(groups, c)), len(of_class(groups, c))]
                     for c in CLASS_ORDER]
                    + [['total', sum(r['ramas'] <= 2 for r in groups), sum(r['ramas'] == 3 for r in groups),
                        sum(r['ramas'] >= 4 for r in groups), len(groups)]]),
              '', f'Los {len(excluded)} excluidos (`cruces_excluidos.csv`) reciben la predicción del SPF como si '
              'tuvieran 3 ramas (kind "predicted").',
              '', '## Semáforo y rotondas', '',
              table(['clase', '% con semáforo (todos)', '% con semáforo (ajuste)'],
                    [[c, share(sum(r['semaforo'] for r in of_class(groups, c)), len(of_class(groups, c))),
                      share(sum(r['semaforo'] for r in of_class(fitted, c)), len(of_class(fitted, c)))]
                     for c in CLASS_ORDER]),
              '', f'Cruces con alguna rama junction=roundabout: {sum(r["rotonda"] for r in groups)} '
              f'(en el ajuste: {sum(r["rotonda"] for r in fitted)}). No es variable del modelo.',
              '', '## Accidentes de cruce por grupo y año', '',
              table(['grupo', 'año', 'en cruces', 'en el ajuste', 'en excluidos'],
                    [[g, y, f'{mass(g, ids, y):.1f}', f'{mass(g, {r["unit"] for r in fitted}, y):.1f}',
                      f'{mass(g, excluded_ids, y):.1f}'] for g in GROUPS for y in YEARS]),
              '', 'Los grupos se solapan y no se suman.',
              '', '## Modelos (binomial negativa NB2, por cruce físico)', '',
              'log μ = log(2) + β0 + ramas_4mas + clase máxima (referencia local) + semáforo. 3 ramas es la '
              'referencia. Errores robustos HC0. Tasas en accidentes por cruce físico y año.']
    for g, model in models.items():
        parts += ['', f'### {g}', ''] + model_lines(model)

    parts += ['', '## Tasas EB (accidentes por cruce físico y año, cruces del ajuste)', '']
    rows = []
    for g in rates:
        for c in CLASS_ORDER:
            sub = of_class(fitted, c)
            values = [rates[g][r['unit']][0] for r in sub]
            if values:
                rows.append([g, c, len(values)] + [f'{np.percentile(values, p):.3f}' for p in (50, 90, 99)]
                            + [f"{np.mean([rates[g][r['unit']][2].w for r in sub]):.3f}"])
    parts.append(table(['grupo', 'clase', 'cruces', 'mediana', 'p90', 'p99', 'w medio'], rows))

    parts += ['', '## Conciliación con las parejas de Santiago y con mi lista anterior', '']
    if reconciliation:
        r = reconciliation
        parts += [f"Las parejas de `PAIRS.json` (PR #14) son {r['pairs']}, con {r['units_both']} unidades distintas en "
                  f"las dos posiciones y {r['units_first']} en la primera. **Las 266 de mi lista anterior son las "
                  'unidades que tienen un vecino posterior en mi orden, es decir, contaba una unidad por pareja**; '
                  'no era una población distinta.', '',
                  table(['resultado en mi agrupación', 'parejas'], sorted(([k, v] for k, v in r['reasons'].items()),
                                                                           key=lambda x: -x[1])),
                  '', f"Mis grupos con más de un nodo son {r['groups_multi']} y reúnen {r['units_in_multi']} unidades; "
                  f"{r['grouped_units_outside_pairs']} de ellas no aparecen en ninguna pareja de Santiago porque él solo "
                  f"compara unidades ajustadas: {r['outside_excluded_there']} estaban excluidas en su población "
                  f"(2 ramas o menos con `area=yes` contado) y {r['outside_neighbours_excluded_there']} solo se "
                  'unen a su grupo a través de unidades excluidas. Las parejas sin vía compartida o a distinto '
                  'nivel no se agrupan: la cercanía no basta.']
    else:
        parts.append('No se ha encontrado `PAIRS.json`; use `--pairs` para conciliar.')

    decisions = [d for m in models.values() for d in m.decisions] or ['No se ha quitado ninguna variable.']
    parts += ['', '## Decisiones automáticas', ''] + ['- ' + d for d in decisions + [
        'Ramas: extremos de tramo con highway de calzada (grupos de corredores), sin area=yes.',
        'Clase máxima: principal > conexion > local > calmada entre esas ramas.',
        f'Semáforo: algún tramo con crossing=traffic_signals a {SIGNAL_RADIUS_M:.0f} m o menos de algún nodo.',
        'Cruces con 0 accidentes: entran en el ajuste.',
        'Cruces físicos con 2 ramas o menos: predicción como cruce de 3 ramas, sin Bayes empírico.',
        'Cada J- recibe la tasa de su cruce físico (`cruces_fisicos.json`): pasar por varias J- del mismo cruce '
        'físico es UNA visita y debe cobrar esa tasa una sola vez.',
        'RateBundle con status "validated" (etiqueta del formato; la adopción científica sigue pendiente de D1–D3). '
        'combined_objective no se implementa.']]

    parts += ['', '## Sensibilidad: cada J- por separado (sin agrupar)', '',
              f'Unidades en el ajuste: {sum(not r["exclusion"] for r in unmerged)} (frente a {len(fitted)} cruces físicos). '
              'Solo informativo: no genera tasas.']
    for g, model in sensitivity.items():
        parts += ['', f'### {g}', ''] + model_lines(model) + ['', *['- ' + d for d in model.decisions]]
    return '\n'.join(parts) + '\n'


def area_effect(units, segments):
    """Units whose branch count or fit membership changes when area=yes segments stop counting."""
    before = {r['unit']: r for r in junction_features(units, segments, count_area=True)}
    after = {r['unit']: r for r in junction_features(units, segments)}
    return dict(changed=sum(before[u]['ramas'] != after[u]['ramas'] for u in after),
                enter=sum(bool(before[u]['exclusion']) and not after[u]['exclusion'] for u in after),
                leave=sum(not before[u]['exclusion'] and bool(after[u]['exclusion']) for u in after),
                excluded_before=sum(bool(r['exclusion']) for r in before.values()),
                excluded_after=sum(bool(r['exclusion']) for r in after.values()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--cascade', type=Path, default=CASCADE_WEIGHTS)
    parser.add_argument('--out', type=Path, default=OUT)
    parser.add_argument('--pairs', type=Path, default=OUT / 'referencia' / 'PAIRS_santiago.json',
                        help='near-unit pairs of the routing side, to reconcile with the groups')
    args = parser.parse_args()

    units = [f['properties'] for f in read(args.data / 'support' / 'units.geojson')['features']]
    segments = load_segments(read(args.data / 'support' / 'segments.geojson')['features'])
    all_events = read(args.data / 'events_enriched.json')
    events = [e for e in all_events if int(e['year']) in YEARS]
    features, groups = physical_junctions(units, segments)
    unmerged = junction_features(units, segments)
    source, weights = load_weights(all_events, args.cascade)
    weights = {e['event_id']: weights[e['event_id']] for e in events}
    counts = unit_counts(events, weights, [r['unit'] for r in features])
    counts_group = group_counts(counts, groups)
    status = 'validated' if source == CASCADE else 'synthetic_test'
    reconciliation = (reconcile_pairs(read(args.pairs), features, groups, units,
                                    {r['unit'] for r in junction_features(units, segments, count_area=True)
                                     if r['exclusion']}) if args.pairs.is_file() else None)

    def fit_all(rows, table_counts):
        fitted = [r for r in rows if not r['exclusion']]
        return {g: fit_junctions(fitted, [observed(table_counts, r['unit'], g) for r in fitted], g) for g in GROUPS}

    models, sensitivity = fit_all(groups, counts_group), fit_all(unmerged, counts)

    def flat(rows):
        return [dict(r, **{k: ';'.join(map(str, v)) for k, v in r.items() if isinstance(v, list)}) for r in rows]

    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / 'cruces_variables.csv', features)
    write_csv(args.out / 'cruces_fisicos_variables.csv', flat(groups))
    write_csv(args.out / 'cruces_excluidos.csv',
              flat([r for r in groups if r['exclusion']]) or [dict.fromkeys(flat(groups)[0], '')])
    write_csv(args.out / 'conteos_cruce.csv',
              [dict(unit=u, year=y, group=g, weighted_events=float(v)) for (u, y, g), v in sorted(counts.items())])
    (args.out / 'cruces_fisicos.json').write_text(
        json.dumps({r['unit']: r['grupo'] for r in features}, indent=1, sort_keys=True), encoding='utf-8')
    (args.out / 'cruces_fisicos_revisar.md').write_text(
        review_markdown(groups, features, segments, units), encoding='utf-8')
    save_models({g: m for g, m in models.items() if m.converged}, args.out / 'spf_models_cruces.json')
    rates = {}
    for group, model in models.items():
        path = args.out / f'rate_bundle_cruces_{group}.json'
        if not model.converged:
            path.unlink(missing_ok=True)
            continue
        rates[group] = junction_rates(model, groups, counts_group)
        bundle = junction_bundle(model, features, groups, source, rates[group], status)
        RateBundle.parse(bundle, mode=MODE[group], years=list(YEARS), allow_test_fixture=status != 'validated')
        path.write_text(json.dumps(bundle, ensure_ascii=False, allow_nan=False), encoding='utf-8')
    (args.out / 'INFORME_CRUCES.md').write_text(
        report(groups, features, counts_group, models, rates, source, sensitivity, unmerged,
               area_effect(units, segments), reconciliation), encoding='utf-8')
    for group, model in models.items():
        print(group, 'converged' if model.converged else 'NOT CONVERGED', 'k=%.4f' % model.k, 'n=%d' % model.n,
              'events=%.1f' % model.events, '; '.join(model.decisions))
    print('physical intersections:', len(groups), 'excluded:', sum(bool(r['exclusion']) for r in groups),
          '| bundles:', status)
    return 0 if all(m.converged for m in models.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
