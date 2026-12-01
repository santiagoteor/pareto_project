"""Fit the corridor SPFs and write coefficients, test RateBundles and the report.

    python -B rates/run_spf.py
    python -B rates/run_spf.py --with-speed-limit   # sensitivity analysis
"""
import argparse
import csv
import hashlib
import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from rates.counts import CASCADE, GROUPS, YEARS, corridor_counts, load_weights  # noqa: E402
from rates.features import OTHER_GROUP, corridor_features  # noqa: E402
from rates.spf import SENSITIVITY_VARIABLES, VARIABLES, fit_spf, save_models  # noqa: E402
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


def rate_bundle(model, features, source):
    """Corridor test bundle. Corridors outside the fit stay unknown, never zero."""
    corridors = {}
    for row in features:
        if row['exclusion']:
            record = dict(mean=None, kind='unknown', provenance='fuera del ajuste SPF: ' + row['exclusion'])
        else:
            record = dict(mean=model.rate(row), kind='predicted',
                          provenance=f'SPF NB2 {model.group}; asignacion={source}; sin Bayes empirico')
        corridors[row['unit']] = record
    return dict(schema='vehicles-rates-1', group=model.group, years=list(YEARS),
                source=f'SPF de corredores de prueba (reference-inputs-v1, {source}); pendiente Bayes empirico',
                representation='spf_nb2_corridor', units=UNITS_LABEL, status='synthetic_test',
                corridors=corridors)


def table(header, rows):
    lines = ['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    lines += ['| ' + ' | '.join(str(v) for v in row) + ' |' for row in rows]
    return '\n'.join(lines)


def report(features, counts, models, source, events, weights, with_limit=False):
    fitted = [r for r in features if not r['exclusion']]
    excluded = [r for r in features if r['exclusion']]
    km = lambda rows: sum(r['reference_km'] or 0 for r in rows)
    in_group = lambda rows, g: [r for r in rows if r['tipo_via'] == g]
    pct = lambda rows, key: f"{100 * sum(r[key] for r in rows) / len(rows):.1f}" if rows else '-'
    source_text = ('cascada (pesos de resources/weighted-inventory-v1)' if source == CASCADE else
                   'asignación actual (solo accidentes confirmados de events_enriched.json); '
                   'la cascada no está integrada en esta rama')
    parts = ['# Índice estadístico: variables de corredor y SPF', '',
             'Datos: reference-inputs-v1. Periodo 2024–2025. Bayes empírico pendiente.', '',
             f'**Asignación usada:** {source_text}.', '',
             '## Corredores por grupo de vía', '']
    parts.append(table(['grupo', 'corredores', 'km', 'en el ajuste', 'km en el ajuste'],
                       [[g, len(in_group(features, g)), f'{km(in_group(features, g)):.1f}',
                         len(in_group(fitted, g)), f'{km(in_group(fitted, g)):.1f}'] for g in ROAD_ORDER]
                       + [['total', len(features), f'{km(features):.1f}', len(fitted), f'{km(fitted):.1f}']]))
    reasons = Counter(r['exclusion'] for r in excluded)
    parts += ['', '## Excluidos del ajuste', '',
              table(['motivo', 'corredores', 'km'],
                    [[k, n, f"{km([r for r in excluded if r['exclusion'] == k]):.2f}"] for k, n in sorted(reasons.items())]),
              '', 'Se aplica un solo motivo por corredor (primero km, después lineage, después tipo). '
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
              'Referencia: vía local. Offset log(reference_km × 2). Errores robustos (HC0). '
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
    tiny = sum(r['reference_km'] < 0.01 for r in fitted)
    invalid = sum(not r['denominator_valid'] for r in fitted)
    parts += ['', '## Decisiones automáticas', '']
    decisions = (removed or ['No se ha quitado ninguna variable en ningún modelo.']) + [
        'Tipo de vía: el highway con más overlap_m sumado entre los segmentos lineage del corredor.',
        'oneway: 1 solo si más de la mitad de la longitud lineage es yes/-1/true; sin etiqueta cuenta como doble sentido.',
        'maxspeed: el valor numérico con más longitud lineage entre los segmentos que lo tienen; '
        f"solo se rellena si ninguno lo tiene ({sum(r['limite_rellenado'] for r in fitted)} corredores del ajuste).",
        'carril_bici: cualquier relación highway=cycleway con estado distinto de rejected.',
        'Corredores con 0 accidentes: entran en el ajuste.',
        'Corredores sin segmentos lineage: grupo "otro", fuera del ajuste.',
        'Errores estándar robustos HC0 en los tres modelos (válidos también con conteos fraccionarios).',
        'RateBundle de prueba: status "synthetic_test" (no admisible en una ejecución científica); '
        f'tasa = μ/(L·años) en {UNITS_LABEL}; los corredores fuera del ajuste quedan como "unknown" sin valor.',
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
              '- Pendiente: Bayes empírico, imputación, comprobación con β libre en log L y validación.']
    return '\n'.join(parts) + '\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=Path, default=DATA)
    parser.add_argument('--cascade', type=Path, default=CASCADE_WEIGHTS)
    parser.add_argument('--out', type=Path)
    parser.add_argument('--with-speed-limit', action='store_true',
                        help='sensitivity analysis with limite_30; writes to outputs/rates/con_limite30')
    args = parser.parse_args()
    args.out = args.out or (OUT / 'con_limite30' if args.with_speed_limit else OUT)
    variables = SENSITIVITY_VARIABLES if args.with_speed_limit else VARIABLES

    inputs = [args.data / 'support' / name for name in ('units.geojson', 'segments.geojson', 'relations.json')]
    inputs.append(args.data / 'events_enriched.json')
    units = [f['properties'] for f in read(inputs[0])['features']]
    tags = {f['properties']['id']: f['properties']['tags'] for f in read(inputs[1])['features']}
    relations = read(inputs[2])
    events = [e for e in read(inputs[3]) if int(e['year']) in YEARS]

    features = corridor_features(units, tags, relations)
    source, weights = load_weights(read(inputs[3]), args.cascade)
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
    for group, model in models.items():
        path = args.out / f'rate_bundle_corredores_{group}.json'
        if not model.converged:
            path.unlink(missing_ok=True)
            continue
        bundle = rate_bundle(model, features, source)
        RateBundle.parse(bundle, mode=MODE[group], years=list(YEARS), allow_test_fixture=True)
        path.write_text(json.dumps(bundle, ensure_ascii=False, allow_nan=False), encoding='utf-8')
    (args.out / 'INFORME.md').write_text(report(features, counts, models, source, events, weights, args.with_speed_limit),
                                         encoding='utf-8')
    (args.out / 'inputs.json').write_text(json.dumps(
        {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in inputs}, indent=2), encoding='utf-8')
    for group, model in models.items():
        print(group, 'converged' if model.converged else 'NOT CONVERGED', 'k=%.4f' % model.k,
              'events=%.1f' % model.events, '; '.join(model.decisions))
    print('assignment:', source, '| report:', args.out / 'INFORME.md')
    return 0 if all(m.converged for m in models.values()) else 1


if __name__ == '__main__':
    sys.exit(main())
