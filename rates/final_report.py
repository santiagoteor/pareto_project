"""INFORME_CORREDORES_FINAL.md: length, free length elasticity and imputation of corridors.

Built from corredores_resumen.json (written by run_spf.py) and, when present, the
validation tables (written by validation.py); either script can refresh it.
"""
import csv
import json
from pathlib import Path

ROADS = ('principal', 'conexion', 'local', 'calmada', 'otro')
ACCIDENT_GROUPS = ('motorised', 'cycling', 'pedestrian')
MAIN = 'SPF'
FIXED = 'offset fijo'


def _table(header, rows):
    lines = ['| ' + ' | '.join(header) + ' |', '|' + '---|' * len(header)]
    return '\n'.join(lines + ['| ' + ' | '.join(str(v) for v in row) + ' |' for row in rows])


def _read(path):
    path = Path(path)
    if not path.is_file():
        return []
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def _validation_section(folder):
    comparisons = [r for r in _read(folder / 'comparaciones.csv') if r['unidad'] == 'corredores']
    versus = [r for r in comparisons if FIXED in r['b'] and r['a'].startswith(MAIN)]
    if not versus:
        return ['La validación aún no se ha ejecutada con esta versión: `python -B rates/validation.py`.']
    lines = ['Diferencia de log-verosimilitud media por corredor, longitud libre menos offset fijo (positivo favorece '
             'a la longitud libre; intervalo 95 % pareado, optimista porque ignora la correlación espacial).', '',
             _table(['grupo', 'prueba', 'diferencia', '± 95 %', 'veredicto', 'MAE libre / fijo'],
                    [[r['grupo'], r['prueba'], f"{float(r['diferencia']):+.4f}", f"{float(r['ic95']):.4f}",
                      r['veredicto'], f"{float(r['mae_a']):.4f} / {float(r['mae_b']):.4f}"]
                     for r in versus])]
    solo = [r for r in comparisons if r['a'].startswith(MAIN) and r['b'].startswith('solo longitud')]
    if solo:
        lines += ['', 'Frente a un modelo solo con la longitud (criterio de las conclusiones, punto 1):', '',
                  _table(['grupo', 'prueba', 'diferencia', '± 95 %', 'veredicto'],
                         [[r['grupo'], r['prueba'], f"{float(r['diferencia']):+.4f}", f"{float(r['ic95']):.4f}",
                           r['veredicto']] for r in solo])]
    free = _read(folder / 'calibracion.csv')
    fixed = _read(folder / 'calibracion_offset_fijo.csv')

    def ratio(rows, group, low, high):
        chosen = [r for r in rows if r['unidad'] == 'corredores' and r['grupo'] == group and low <= int(r['decil']) <= high]
        predicted = sum(float(r['predicho']) for r in chosen)
        return float(sum(float(r['observado']) for r in chosen) / predicted) if predicted else float('nan')

    if free and fixed:
        lines += ['', 'Calibración, observado/predicho (1 es perfecto), en los deciles bajos y altos de μ:', '',
                  _table(['grupo', 'deciles 1–3 libre', 'deciles 1–3 fijo', 'decil 10 libre', 'decil 10 fijo'],
                         [[g, f'{ratio(free, g, 1, 3):.2f}', f'{ratio(fixed, g, 1, 3):.2f}',
                           f'{ratio(free, g, 10, 10):.2f}', f'{ratio(fixed, g, 10, 10):.2f}'] for g in ACCIDENT_GROUPS])]
    by_length = _read(folder / 'calibracion_longitud.csv')
    if by_length:
        lines += ['', 'Calibración por quintiles de longitud (observado/predicho; el quintil 1 son los corredores más '
                  'cortos):', '']
        rows = []
        for g in ACCIDENT_GROUPS:
            for model in ('libre', 'offset fijo'):
                chosen = sorted((r for r in by_length if r['grupo'] == g and r['modelo'] == model),
                                key=lambda r: int(r['quintil']))
                if chosen:
                    rows.append([g, model] + [f"{float(r['observado']) / float(r['predicho']):.2f}" for r in chosen]
                                + [f"{float(chosen[0]['longitud_media_m']):.1f} m"])
        lines.append(_table(['grupo', 'modelo', 'Q1', 'Q2', 'Q3', 'Q4', 'Q5', 'longitud media Q1'], rows))
    return lines


def write_final_report(out_dir):
    out_dir = Path(out_dir)
    summary_path = out_dir / 'corredores_resumen.json'
    if not summary_path.is_file():
        return None
    s = json.loads(summary_path.read_text(encoding='utf-8'))
    o, groups = s['solape'], s['grupos']
    first = next(iter(groups.values()))
    parts = ['# Corredores: longitud, elasticidad libre e imputación', '',
             f"Datos: reference-inputs-v1, 2024–2025, asignación {s['asignacion']}. Estado de los bundles: "
             f"{s['estado']}. Longitud: {'coeficiente libre (modelo principal)' if s['longitud_libre'] else 'offset fijo (SENSIBILIDAD)'}.",
             '', '## 1. Longitud y cruces', '',
             'La partición de rutas asigna cada trozo a una sola clase (corredor, cruce o sin clasificar), pero el '
             '`reference_km` de un corredor solo pierde los círculos de 10 m de los cruces de su mismo nivel literal. '
             'Los metros del eje que caen en el círculo de un cruce de otro nivel siguen dentro de `reference_km`.', '',
             _table(['', ''],
                    [['corredores con metros dentro de un círculo de cruce', o['corredores_con_solape']],
                     ['metros solapados', f"{o['metros_solapados']:.1f} m de {o['km_referencia_total'] * 1000:,.0f} m "
                                          f"({100 * o['metros_solapados'] / (o['km_referencia_total'] * 1000):.2f} %)"],
                     ['de ellos, corredores que estaban en el ajuste', o['corredores_del_ajuste_con_solape']],
                     ['corredores que se quedan sin longitud y salen del ajuste', o['corredores_que_pasan_a_excluidos']],
                     ['km de referencia de esos corredores', f"{o['km_de_referencia_de_esos']:.4f}"]]),
             '', 'Al clasificar un trozo de ruta (`context.classify`) la regla es exclusiva: o corredor, o cruce, o sin '
             'clasificar. Un trozo de corredor solo cuenta como metros del corredor si su denominador es válido '
             '(`evaluate_path`); si no, se anota como `invalid_denominator_m`, sin tasa. '
             f"{o['ajuste_con_denominador_no_valido']} corredores del ajuste ({o['km_ajuste_con_denominador_no_valido']:.2f} km) "
             'tienen `denominator_valid = false`: tienen tasa aquí, pero los metros de ruta que recorren no se les '
             'asignan en la partición actual. Conviene que Santiago lo revise.', '',
             'Se usa `longitud_km = reference_km − metros solapados` en todo el modelo. Los corredores que quedan '
             'con longitud ≤ 0 pasan a excluidos (`longitud_solapada_con_cruce`) y no se pueden imputar.', '',
             'Accidentes (2024 / 2025) que estaban en esos corredores y dejan de contar en el ajuste:', '',
             _table(['grupo', '2024', '2025'], [[g, f"{v['accidentes_en_corredores_sin_longitud_tras_solape']['2024']:.1f}",
                                                 f"{v['accidentes_en_corredores_sin_longitud_tras_solape']['2025']:.1f}"]
                                                for g, v in groups.items()]),
             '', '## 2. Elasticidad de la longitud', '',
             'μ ∝ longitud^βL. βL = 1 equivale al offset fijo. Intervalos HC0.', '']
    parts.append(_table(['grupo', 'βL', 'error', 'IC 95 %', 'contiene 1'],
                        [[g, f"{v['elasticidad']['beta']:.3f}", f"{v['elasticidad']['se']:.3f}",
                          f"[{v['elasticidad']['low']:.3f}, {v['elasticidad']['high']:.3f}]",
                          'sí' if v['elasticidad']['contains_one'] else 'no'] if v['elasticidad'] else
                         [g, '-', '-', 'offset fijo', '-'] for g, v in groups.items()]))
    parts += ['', '## 3. Estimados, imputados y desconocidos por grupo de vía', '',
              'Estimado: corredor del ajuste con tasa EB. Imputado: fuera del ajuste, con longitud > 0 y etiquetas OSM '
              'de sus tramos de referencia; recibe la predicción del SPF (peso EB w = 1). Desconocido: no se puede '
              'predecir; sin tasa (nunca cero). La tabla es la misma para los tres grupos de accidentes. '
              'Los km son longitud_km; en los desconocidos se añade el km de referencia.', '']
    rows = []
    for road in ROADS:
        e = first['por_grupo_de_via'][road]
        rows.append([road, e['estimado']['n'], f"{e['estimado']['km']:.2f}", e['imputado']['n'],
                     f"{e['imputado']['km']:.6f}", e['desconocido']['n'], f"{e['desconocido']['km']:.4f}",
                     f"{e['desconocido']['km_referencia']:.4f}"])
    total = [sum(first['por_grupo_de_via'][r][k]['n'] for r in ROADS) for k in ('estimado', 'imputado', 'desconocido')]
    rows.append(['total'] + [total[0], f"{sum(first['por_grupo_de_via'][r]['estimado']['km'] for r in ROADS):.2f}",
                             total[1], f"{sum(first['por_grupo_de_via'][r]['imputado']['km'] for r in ROADS):.6f}",
                             total[2], f"{sum(first['por_grupo_de_via'][r]['desconocido']['km'] for r in ROADS):.4f}",
                             f"{sum(first['por_grupo_de_via'][r]['desconocido']['km_referencia'] for r in ROADS):.4f}"])
    parts.append(_table(['grupo de vía', 'estimados', 'km', 'imputados', 'km', 'desconocidos', 'km', 'km de referencia'], rows))
    parts += ['', 'Motivos de los desconocidos y listas completas: `corredores_desconocidos.csv`, '
              '`corredores_imputados.csv`.', '', '## 4. Dispersión de la tasa por km', '',
              'Con βL < 1 la tasa por km es μ/(longitud × años) y crece al acortar la longitud. Comprobar que los '
              'metros de ruta asignados a un corredor no superan su `longitud_km`; en caso contrario la '
              'contribución a H de ese corredor puede inflarse.', '',
              _table(['grupo', 'mediana', 'p99', 'máximo', 'corredores > 100 × mediana', 'máximo de las imputadas'],
                     [[g, f"{v['tasas']['mediana']:.2f}", f"{v['tasas']['p99']:.2f}", f"{v['tasas']['maximo']:.1f}",
                       v['tasas']['por_encima_de_100_medianas'],
                       'ninguna' if v['tasas']['imputadas_maximo'] is None else f"{v['tasas']['imputadas_maximo']:.1f}"]
                      for g, v in groups.items()]),
              '', '## 5. Validación: longitud libre frente a offset fijo', ''] + _validation_section(out_dir / 'validacion')
    text = '\n'.join(parts) + '\n'
    (out_dir / 'INFORME_CORREDORES_FINAL.md').write_text(text, encoding='utf-8')
    return text
