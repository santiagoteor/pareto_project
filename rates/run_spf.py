"""Fit the corridor SPFs, apply empirical Bayes and write coefficients, RateBundles and the report.

    python -B rates/run_spf.py
    python -B rates/run_spf.py --with-speed-limit   # sensitivity analysis
"""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np  # noqa: E402

from rates.counts import CASCADE, GROUPS, YEARS, corridor_counts, load_weights  # noqa: E402
from rates.eb import empirical_bayes  # noqa: E402
from rates.final_report import write_final_report  # noqa: E402
from rates.features import OTHER_GROUP, corridor_features, reference_features  # noqa: E402
from rates.lengths import load_overlaps  # noqa: E402
from rates.spf import (LENGTH, PROPORTIONAL_VARIABLES, ROAD_TYPES, SENSITIVITY_VARIABLES, VARIABLES,  # noqa: E402
                       fit_spf, length_elasticity, save_models)
from src.arc_routing.rate_interface import RateBundle  # noqa: E402

DATA = ROOT / 'resources' / 'data' / 'outputs' / 'harmonized-history'
CASCADE_WEIGHTS = ROOT / 'resources' / 'weighted-inventory-v1' / 'EVENT_WEIGHTS.csv'
OUT = ROOT / 'outputs' / 'rates'
UNITS_LABEL = 'estimated-assigned-events/km/year'
MODE = {'motorised': 'driving', 'cycling': 'cycling', 'pedestrian': 'walking'}
ROAD_ORDER = ('principal', 'conexion', 'local', 'calmada', OTHER_GROUP)


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write_csv(path, rows):
    with Path(path).open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def corridor_eb(model, features, counts):
    """{unit: EBEstimate} for the corridors of the fit; exposure is longitud_km x years."""
    result = {}
    for row in features:
        if not row['exclusion']:
            observed = sum((counts.get((row['unit'], year, model.group), Fraction()) for year in YEARS), Fraction())
            result[row['unit']] = empirical_bayes(model.rate(row), observed,
                                                  row[LENGTH] * model.years, model.k)
    return result


def unknown_reason(row, reference):
    """Why a corridor outside the fit cannot be imputed, or None if it can."""
    if row['exclusion'] == 'reference_km_nulo_o_cero':
        return 'longitud_cero (trocito dentro de un cruce)'
    if row['exclusion'] == 'longitud_solapada_con_cruce':
        return 'longitud_cero_tras_quitar_metros_de_cruce'
    if reference is None:
        return 'sin_etiquetas_osm_suficientes'
    if reference['tipo_via'] not in ROAD_TYPES:
        return 'tipo_de_via_sin_modelo'
    return None


def impute_corridors(model, features, references):
    """{unit: dict(rate, mu, row)} for corridors outside the fit that can be predicted.

    A corridor with longitud_km > 0 and enough OSM tags on its original reference segments gets the
    SPF prediction; as no accidents are used, its empirical Bayes weight is 1.
    """
    result = {}
    for row in features:
        if not row['exclusion'] or unknown_reason(row, references.get(row['unit'])):
            continue
        reference = references[row['unit']]
        predicted = dict(row, tipo_via=reference['tipo_via'], oneway=reference['oneway'],
                         carril_bici=reference['carril_bici'])
        rate = model.rate(predicted)
        result[row['unit']] = dict(rate=rate, mu=rate * row[LENGTH] * model.years, row=predicted,
                                   highway=reference['highway'])
    return result


def rate_bundle(model, features, source, estimates, status='validated', imputed=None, references=None):
    """Corridor EB bundle. Imputed corridors are 'predicted'; those that cannot be predicted stay unknown."""
    imputed = imputed or {}
    corridors = {}
    for row in features:
        if not row['exclusion']:
            e = estimates[row['unit']]
            record = dict(mean=e.rate, kind='estimated',
                          provenance=f'EB con SPF NB2 {model.group}; asignacion={source}; '
                                     f'mu={e.mu:.6g}; N={e.observed:.6g}; w={e.w:.6g}; k={e.k:.6g}')
        elif row['unit'] in imputed:
            i = imputed[row['unit']]
            record = dict(mean=i['rate'], kind='predicted',
                          provenance=f"imputed (EB weight w=1); SPF NB2 {model.group}; asignacion={source}; "
                                     f"motivo={row['exclusion']}; etiquetas de los tramos de referencia "
                                     f"(highway={i['highway']}); mu={i['mu']:.6g}; k={model.k:.6g}")
        else:
            reason = unknown_reason(row, (references or {}).get(row['unit']))
            record = dict(mean=None, kind='unknown',
                          provenance=f"fuera del ajuste SPF ({row['exclusion']}) y no imputable: {reason}")
        corridors[row['unit']] = record
    return dict(schema='vehicles-rates-1', group=model.group, years=list(YEARS),
                source=f'Bayes empirico sobre SPF de corredores (reference-inputs-v1, {source})',
                representation='eb_nb2_corridor', units=UNITS_LABEL, status=status,
                corridors=corridors)


def eb_report(features, estimates, checks):
    """Spanish report section: weights, rate comparison and length elasticity."""
    kind = {r['unit']: r['tipo_via'] for r in features}
    groups = list(estimates)
    parts = ['', '## Bayes empírico', '',
             'w = 1/(1 + k·μ); N_EB = w·μ + (1 − w)·N; tasa EB = N_EB / (longitud_km × 2). '
             'N es la masa asignada 2024–2025 (puede ser fraccionaria). w cercano a 1 significa que manda el SPF.',
             '', '### w medio por grupo de vía', '']

    def mean_w(group, road):
        return np.mean([e.w for u, e in estimates[group].items() if road is None or kind[u] == road])

    parts.append(table(['grupo de vía'] + groups,
                       [[road or 'todos'] + [f'{mean_w(g, road):.3f}' for g in groups]
                        for road in ROAD_ORDER[:4] + (None,)]))
    parts += ['', '### Tasas por km y año: SPF, observada y EB', '',
              'Sobre los corredores del ajuste. La observada es N/(longitud_km × 2); su mediana es 0 donde la mayoría no '
              'tiene accidentes y sus percentiles altos los dominan los corredores muy cortos.', '']
    rows = []
    for g in groups:
        values = list(estimates[g].values())
        for name, rate in (('SPF', [e.mu / e.exposure for e in values]),
                           ('observada', [e.observed / e.exposure for e in values]),
                           ('EB', [e.rate for e in values])):
            rows.append([g, name] + [f'{np.percentile(rate, p):.2f}' for p in (50, 90, 99)])
    parts.append(table(['grupo', 'tasa', 'mediana', 'p90', 'p99'], rows))
    parts += ['', '### Elasticidad de la longitud', '',
              'βL es el exponente de la longitud: μ ∝ longitud^βL. Con βL = 1 los accidentes son proporcionales a la '
              'longitud (offset fijo). Intervalo con errores HC0.', '']
    parts.append(table(['grupo', 'βL', 'error', 'IC 95 %', 'contiene 1'],
                       [[g, f"{c['beta']:.3f}", f"{c['se']:.3f}", f"[{c['low']:.3f}, {c['high']:.3f}]",
                         'sí' if c['contains_one'] else 'no'] if c else [g, '-', '-', 'sin término de longitud', '-']
                        for g, c in checks.items()]))
    parts.append('')
    for g, c in checks.items():
        if c is None:
            parts.append(f'- {g}: este ajuste usa la longitud como offset fijo.')
        elif c['contains_one']:
            parts.append(f'- {g}: el intervalo contiene 1; la proporcionalidad con la longitud sería aceptable.')
        else:
            parts.append(f"- {g}: el intervalo NO contiene 1 (βL = {c['beta']:.3f}); los accidentes crecen menos "
                         'que la longitud.')
    return parts


def table(header, rows):
    lines = ['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    lines += ['| ' + ' | '.join(str(v) for v in row) + ' |' for row in rows]
    return '\n'.join(lines)


def report(features, counts, models, source, events, weights, with_limit=False, eb_section=(), free_length=True):
    fitted = [r for r in features if not r['exclusion']]
    excluded = [r for r in features if r['exclusion']]
    km = lambda rows: sum(r[LENGTH] or 0 for r in rows)
    ref_km = lambda rows: sum(r['reference_km'] or 0 for r in rows)
    in_group = lambda rows, g: [r for r in rows if r['tipo_via'] == g]
    pct = lambda rows, key: f"{100 * sum(r[key] for r in rows) / len(rows):.1f}" if rows else '-'
    source_text = ('cascada (pesos de resources/weighted-inventory-v1)' if source == CASCADE else
                   'asignación actual (solo accidentes confirmados de events_enriched.json); '
                   'la cascada no está integrada en esta rama')
    parts = ['# Índice estadístico: variables de corredor y SPF', '',
             'Datos: reference-inputs-v1. Periodo 2024–2025.', '',
             f'**Asignación usada:** {source_text}.', '',
             '## Corredores por grupo de vía', '']
    parts.append(table(['grupo', 'corredores', 'km', 'en el ajuste', 'km en el ajuste'],
                       [[g, len(in_group(features, g)), f'{km(in_group(features, g)):.1f}',
                         len(in_group(fitted, g)), f'{km(in_group(fitted, g)):.1f}'] for g in ROAD_ORDER]
                       + [['total', len(features), f'{km(features):.1f}', len(fitted), f'{km(fitted):.1f}']]))
    reasons = Counter(r['exclusion'] for r in excluded)
    parts += ['', '## Excluidos del ajuste', '',
              table(['motivo', 'corredores', 'km de referencia', 'longitud_km'],
                    [[k, n, f"{ref_km([r for r in excluded if r['exclusion'] == k]):.4f}",
                      f"{km([r for r in excluded if r['exclusion'] == k]):.4f}"] for k, n in sorted(reasons.items())]),
              '', 'Se aplica un solo motivo por corredor (primero km, después solape con cruces, después lineage, después tipo). '
              'Lista completa: `corredores_excluidos.csv`.']
    other = Counter(str(r['highway']) for r in features if r['tipo_via'] == OTHER_GROUP)
    parts += ['', 'Valores de `highway` en "otro" (None = sin segmentos lineage): '
              + (', '.join(f'{k}: {v}' for k, v in sorted(other.items())) or 'ninguno') + '.']
    parts += ['', '## Variables por grupo (corredores del ajuste)', '',
              table(['grupo', '% oneway', '% carril_bici', '% limite_30', 'límites rellenados', 'valor de relleno'],
                    [[g, pct(in_group(fitted, g), 'oneway'), pct(in_group(fitted, g), 'carril_bici'),
                      pct(in_group(fitted, g), 'limite_30'),
                      sum(r['limite_rellenado'] for r in in_group(fitted, g)),
                      1 if g in ('local', 'calmada') else 0] for g in ROAD_ORDER[:4]])]
    fitted_ids = {r['unit'] for r in fitted}
    mass = lambda g, y, ids: float(sum((v for (u, year, group), v in counts.items()
                                       if group == g and year == y and (ids is None or u in ids)), Fraction()))
    parts += ['', '## Accidentes de corredor por grupo y año', '', f'Origen: {source_text}.', '',
              table(['grupo', 'año', 'en corredores', 'en el ajuste', 'en corredores excluidos'],
                    [[g, y, f'{mass(g, y, None):.1f}', f'{mass(g, y, fitted_ids):.1f}',
                      f'{mass(g, y, None) - mass(g, y, fitted_ids):.1f}'] for g in GROUPS for y in YEARS]),
              '', 'Un accidente puede estar en varios grupos; no se suman los grupos entre sí.']
    assigned = sum(1 for w in weights.values() if w)
    parts += ['', f'Accidentes únicos 2024–2025: {len(events)}; asignados a alguna unidad: {assigned}; '
              f'fuera: {len(events) - assigned}.']
    parts += ['', '## Modelos (binomial negativa NB2)', '',
              ('log μ = log(2) + β0 + βL·log(longitud_km) + variables; referencia: vía local. ' if free_length else
               'Sensibilidad con offset fijo: log μ = log(longitud_km × 2) + β0 + variables; referencia: vía local. ')
              + 'Errores robustos (HC0). '
              'k es el parámetro de dispersión (Var = μ + k·μ²).']
    for g, m in models.items():
        parts += ['', f'### {g}', '',
                  f'n = {m.n} corredores; accidentes = {m.events:.1f}; converge: {"sí" if m.converged else "NO"}; '
                  f'k = {m.k:.4f}; log-verosimilitud = {m.log_likelihood:.1f}' if m.converged else
                  f'n = {m.n} corredores; accidentes = {m.events:.1f}; converge: NO', '']
        parts.append(table(['término', 'coeficiente', 'error', 'p-valor', 'exp(coef)'],
                           [[name, f"{c['beta']:.4f}", f"{c['se']:.4f}", f"{c['p']:.3g}",
                             '-' if name == 'alpha' else f"{2.718281828459045 ** c['beta']:.3f}"]
                            for name, c in m.coefficients.items()]))
    removed = [d for m in models.values() for d in m.decisions]
    tiny = sum(r[LENGTH] < 0.01 for r in fitted)
    invalid = sum(not r['denominator_valid'] for r in fitted)
    parts += ['', '## Decisiones automáticas', '']
    decisions = (removed or ['No se ha quitado ninguna variable en ningún modelo.']) + [
        'Longitud: longitud_km = reference_km menos los metros del eje dentro del círculo de 10 m de algún cruce '
        '(rates/lengths.py); si queda ≤ 0 el corredor sale del ajuste (longitud_solapada_con_cruce).',
        'Tipo de vía: el highway con más overlap_m sumado entre los segmentos lineage del corredor.',
        'oneway: 1 solo si más de la mitad de la longitud lineage es yes/-1/true; sin etiqueta cuenta como doble sentido.',
        'maxspeed: el valor numérico con más longitud lineage entre los segmentos que lo tienen; '
        f"solo se rellena si ninguno lo tiene ({sum(r['limite_rellenado'] for r in fitted)} corredores del ajuste).",
        'carril_bici: cualquier relación highway=cycleway con estado distinto de rejected.',
        'Corredores con 0 accidentes: entran en el ajuste.',
        'Corredores sin segmentos lineage: grupo "otro", fuera del ajuste.',
        'Errores estándar robustos HC0 en los tres modelos (válidos también con conteos fraccionarios).',
        ('RateBundle de sensibilidad o sin cascada: status "synthetic_test"; ' if with_limit or source != CASCADE else
         'RateBundle: status "validated" (etiqueta del formato; la adopción científica sigue pendiente de D1–D3); ')
        + f'tasa = N_EB/(L·años) en {UNITS_LABEL}; los corredores fuera del ajuste quedan como "unknown" sin valor.',
    ]
    parts += ['- ' + d for d in decisions]
    parts += ['', '## Avisos para revisar', '',
              f'- {tiny} corredores del ajuste miden menos de 10 m de referencia.',
              f'- {invalid} corredores del ajuste tienen denominator_valid = false; se incluyen porque el '
              'criterio de exclusión pedido es solo reference_km 0 o nulo.',
              ('- ANÁLISIS DE SENSIBILIDAD: este ajuste incluye limite_30; no es el modelo principal.' if with_limit
               else '- limite_30 no entra en el modelo (punto 1 de las conclusiones); las columnas de velocidad son '
                    'solo descriptivas. Sensibilidad: `run_spf.py --with-speed-limit`.'),
              '- carril_bici sale de relations.json; el documento de conclusiones incluye además etiquetas '
              'cycleway*. Decidido: no se usan esas etiquetas.',
              '- Los corredores fuera del ajuste con longitud_km > 0 y etiquetas OSM se imputan con la predicción del SPF '
              '(ver INFORME_CORREDORES_FINAL.md).']
    parts += list(eb_section)
    return '\n'.join(parts) + '\n'


def road_summary(features, estimates, imputed, references):
    """Corridors and kilometres by road group: estimated (EB), imputed (SPF) and unknown."""
    result = {}
    for road in ROAD_ORDER:
        entry = dict(estimado=dict(n=0, km=0.0), imputado=dict(n=0, km=0.0), desconocido=dict(n=0, km=0.0, km_referencia=0.0))
        for r in features:
            if not r['exclusion']:
                kind, group = 'estimado', r['tipo_via']
            elif r['unit'] in imputed:
                kind, group = 'imputado', imputed[r['unit']]['row']['tipo_via']
            else:
                kind = 'desconocido'
                ref = references.get(r['unit'])
                group = ref['tipo_via'] if ref else OTHER_GROUP
            if group != road:
                continue
            entry[kind]['n'] += 1
            entry[kind]['km'] += r[LENGTH] or 0.0
            if kind == 'desconocido':
                entry[kind]['km_referencia'] += r['reference_km'] or 0.0
        result[road] = entry
    return result


def rate_statistics(estimates, imputed):
    """Spread of the per-km rates: the free length exponent makes very short corridors extreme."""
    values = sorted(e.rate for e in estimates.values())
    imputed_values = sorted(i['rate'] for i in imputed.values())
    median = float(np.median(values))
    return dict(mediana=median, p99=float(np.percentile(values, 99)), maximo=values[-1],
                por_encima_de_100_medianas=sum(v > 100 * median for v in values),
                imputadas_maximo=imputed_values[-1] if imputed_values else None)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--cascade', type=Path, default=CASCADE_WEIGHTS)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--with-speed-limit', action='store_true',
                        help='sensitivity analysis with limite_30; writes to outputs/rates/con_limite30')
    parser.add_argument('--fixed-length-offset', action='store_true',
                        help='sensitivity analysis with the length as a fixed offset (beta 1); writes to '
                             'outputs/rates/offset_fijo')
    args = parser.parse_args()
    suffix = '_'.join(name for flag, name in ((args.fixed_length_offset, 'offset_fijo'),
                                              (args.with_speed_limit, 'con_limite30')) if flag)
    args.out = args.out or (OUT / suffix if suffix else OUT)
    variables = PROPORTIONAL_VARIABLES if args.fixed_length_offset else VARIABLES
    if args.with_speed_limit:
        variables = variables + ('limite_30',)

    support = args.data / 'support'
    inputs = [support / name for name in ('units.geojson', 'segments.geojson', 'relations.json', 'axes.geojson')]
    inputs.append(args.data / 'events_enriched.json')
    units = [f['properties'] for f in read(inputs[0])['features']]
    segment_features = read(inputs[1])['features']
    tags = {f['properties']['id']: f['properties']['tags'] for f in segment_features}
    lengths = {f['properties']['id']: f['properties']['length_m'] for f in segment_features}
    relations = read(inputs[2])
    all_events = read(inputs[4])
    events = [e for e in all_events if int(e['year']) in YEARS]

    overlap = load_overlaps(support, read)
    features = corridor_features(units, tags, relations, overlap)
    by_unit = defaultdict(list)
    for r in relations:
        by_unit[r['unit']].append(r)
    references = {u['id']: reference_features(u, tags, lengths, by_unit[u['id']]) for u in units if u['type'] == 'corridor'}
    source, weights = load_weights(all_events, args.cascade)
    weights = {e['event_id']: weights[e['event_id']] for e in events}
    counts = corridor_counts(events, weights, [r['unit'] for r in features])
    fitted = [r for r in features if not r['exclusion']]
    models = {}
    for group in GROUPS:
        y = [sum((counts.get((r['unit'], year, group), Fraction()) for year in YEARS), Fraction()) for r in fitted]
        models[group] = fit_spf(fitted, y, group, len(YEARS), variables)

    args.out.mkdir(parents=True, exist_ok=True)
    write_csv(args.out / 'corredores_variables.csv', features)
    write_csv(args.out / 'corredores_excluidos.csv',
              [r for r in features if r['exclusion']] or [dict.fromkeys(features[0], '')])
    write_csv(args.out / 'conteos_corredor.csv',
              [dict(unit=u, year=y, group=g, weighted_events=float(v))
               for (u, y, g), v in sorted(counts.items())])
    save_models({g: m for g, m in models.items() if m.converged}, args.out / 'spf_models.json')
    # Only the main model on the cascade inventory is released as validated.
    status = 'validated' if source == CASCADE and not (args.with_speed_limit or args.fixed_length_offset) else 'synthetic_test'
    estimates, checks, imputed_by_group, summary = {}, {}, {}, {}
    for group, model in models.items():
        path = args.out / f'rate_bundle_corredores_{group}.json'
        if not model.converged:
            path.unlink(missing_ok=True)
            continue
        estimates[group] = corridor_eb(model, features, counts)
        checks[group] = length_elasticity(model)
        imputed_by_group[group] = impute_corridors(model, features, references)
        bundle = rate_bundle(model, features, source, estimates[group], status, imputed_by_group[group], references)
        RateBundle.parse(bundle, mode=MODE[group], years=list(YEARS), allow_test_fixture=status != 'validated')
        path.write_text(json.dumps(bundle, ensure_ascii=False, allow_nan=False), encoding='utf-8')
        lost = {year: float(sum((counts.get((r['unit'], year, group), Fraction()) for r in features
                                 if r['exclusion'] == 'longitud_solapada_con_cruce'), Fraction())) for year in YEARS}
        summary[group] = dict(elasticidad=checks[group], por_grupo_de_via=road_summary(features, estimates[group],
                                                                                   imputed_by_group[group], references),
                              tasas=rate_statistics(estimates[group], imputed_by_group[group]),
                              accidentes_en_corredores_sin_longitud_tras_solape=lost,
                              k=model.k, converge=model.converged)
    unknown = [dict(unit=r['unit'], motivo=unknown_reason(r, references.get(r['unit'])), exclusion=r['exclusion'],
                    reference_km=r['reference_km'], solape_cruce_m=r['solape_cruce_m'], longitud_km=r[LENGTH],
                    tipo_via_referencia=(references.get(r['unit']) or {}).get('tipo_via'),
                    highway_referencia=(references.get(r['unit']) or {}).get('highway'))
               for r in features if r['exclusion'] and unknown_reason(r, references.get(r['unit']))]
    write_csv(args.out / 'corredores_desconocidos.csv', unknown or [dict.fromkeys(
        ('unit', 'motivo', 'exclusion', 'reference_km', 'solape_cruce_m', 'longitud_km', 'tipo_via_referencia',
         'highway_referencia'), '')])
    imputed_rows = [dict(unit=u, group=g, tipo_via=i['row']['tipo_via'], highway=i['highway'], longitud_km=i['row'][LENGTH],
                         tasa_km_ano=i['rate'], mu=i['mu'], exclusion=i['row']['exclusion'])
                    for g, items in imputed_by_group.items() for u, i in items.items()]
    write_csv(args.out / 'corredores_imputados.csv', imputed_rows or [dict.fromkeys(
        ('unit', 'group', 'tipo_via', 'highway', 'longitud_km', 'tasa_km_ano', 'mu', 'exclusion'), '')])
    overlap_summary = dict(
        corredores_con_solape=len(overlap), metros_solapados=sum(overlap.values()),
        km_referencia_total=sum(r['reference_km'] or 0 for r in features),
        corredores_del_ajuste_con_solape=sum(1 for r in features if r['solape_cruce_m'] > 0 and r['reference_km'] > 0),
        corredores_que_pasan_a_excluidos=sum(r['exclusion'] == 'longitud_solapada_con_cruce' for r in features),
        km_de_referencia_de_esos=sum(r['reference_km'] for r in features if r['exclusion'] == 'longitud_solapada_con_cruce'),
        ajuste_con_denominador_no_valido=sum(not r['denominator_valid'] for r in fitted),
        km_ajuste_con_denominador_no_valido=sum(r[LENGTH] for r in fitted if not r['denominator_valid']))
    (args.out / 'corredores_resumen.json').write_text(json.dumps(
        dict(solape=overlap_summary, grupos=summary, longitud_libre=not args.fixed_length_offset, asignacion=source,
             estado=status), ensure_ascii=False, indent=1, allow_nan=False), encoding='utf-8')
    section = eb_report(features, estimates, checks)
    (args.out / 'INFORME.md').write_text(
        report(features, counts, models, source, events, weights, args.with_speed_limit, section,
               free_length=not args.fixed_length_offset), encoding='utf-8')
    write_final_report(args.out)
    (args.out / 'inputs.json').write_text(json.dumps(
        {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}, indent=2), encoding='utf-8')
    for group, model in models.items():
        print(group, 'converged' if model.converged else 'NOT CONVERGED', 'k=%.4f' % model.k,
              'events=%.1f' % model.events, '; '.join(model.decisions))
    for group, c in checks.items():
        print(group, 'length elasticity:', c and {k: round(c[k], 3) for k in ('beta', 'low', 'high')})
    print('overlap:', overlap_summary)
    print('assignment:', source, '| bundles:', status, '| report:', args.out / 'INFORME.md')
    return 0 if all(m.converged for m in models.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
