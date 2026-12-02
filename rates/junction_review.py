"""Evidence for reviewing the physical-intersection groups by hand."""
import math

from rates.features import road_group
from rates.junctions import CLASS_ORDER, GROUP_RADIUS_M


def _distance(a, b):
    return math.dist((a['x'], a['y']), (b['x'], b['y']))


def reconcile_pairs(pairs, features, groups, units, population_excluded=frozenset()):
    """Compare the groups with a list of near-unit pairs (first, second, distance, shared ways).

    A pair is explained when both units are in one group; otherwise the first
    failing condition of the grouping rule is given. population_excluded holds the
    units the pairs' author left out (fitted-to-fitted pairs only), to explain grouped
    units that appear in no pair.
    """
    owner = {u: g['unit'] for g in groups for u in g['members']}
    by_unit = {r['unit']: r for r in features}
    signature = {u['id']: tuple(u['signature']) for u in units}
    reasons, rows = {}, []
    for p in pairs:
        a, b = p['first'], p['second']
        if a not in owner or b not in owner:
            reason = 'unidad desconocida'
        elif owner[a] == owner[b]:
            reason = 'agrupados'
        elif not p['shared_ways']:
            reason = 'sin vía de calzada compartida'
        elif signature[a] != signature[b]:
            reason = 'distinto nivel'
        elif _distance(by_unit[a], by_unit[b]) >= GROUP_RADIUS_M:
            reason = 'a 15 m o más con las coordenadas de este informe'
        else:
            reason = 'otra'
        reasons[reason] = reasons.get(reason, 0) + 1
        rows.append(dict(first=a, second=b, razon=reason))
    first = {p['first'] for p in pairs}
    both = first | {p['second'] for p in pairs}
    multi = [g for g in groups if g['n_members'] > 1]
    outside = {u for g in multi for u in g['members']} - both
    own_excluded = sum(u in population_excluded for u in outside)
    # A fitted unit with a fitted neighbour within 15 m would be in a pair, so the rest only
    # reach their group through units the pairs' author left out.
    return dict(pairs=len(pairs), units_first=len(first), units_both=len(both), reasons=reasons,
                groups_multi=len(multi), units_in_multi=sum(g['n_members'] for g in multi),
                grouped_units_outside_pairs=len(outside), outside_excluded_there=own_excluded,
                outside_neighbours_excluded_there=len(outside) - own_excluded, rows=rows)


def suspicious(groups, n=15):
    """The n groups most worth checking: most members, most extended, most mixed classes."""
    multi = [g for g in groups if g['n_members'] > 1]
    rankings = (sorted(multi, key=lambda g: (-g['n_members'], -g['extent_m'], g['unit'])),
                sorted(multi, key=lambda g: (-g['extent_m'], -g['n_members'], g['unit'])),
                sorted(multi, key=lambda g: (-len(g['clases']), -g['n_members'], -g['extent_m'], g['unit'])))
    chosen, i = [], 0
    while len(chosen) < min(n, len(multi)):
        for ranking in rankings:
            while i < len(ranking) and ranking[i] in chosen:
                i += 1
            if i < len(ranking) and len(chosen) < n:
                chosen.append(ranking[i])
    return chosen


def review_markdown(groups, features, segments, units, n=15):
    by_unit = {r['unit']: r for r in features}
    ways = {}
    for s in segments:
        ways.setdefault(str(s['way']), s['tags'])
    names = {u['id']: u for u in units}
    lines = ['# Cruces físicos para revisar a mano', '',
             f'Los {n} grupos con más nodos, más extensión o más clases de vía distintas (por ese orden de '
             'prioridad, alternando). Cada grupo une nodos a menos de 15 m que comparten una vía de calzada y '
             'tienen el mismo nivel. Compara en el mapa si son un solo cruce físico. Enlaces de OpenStreetMap '
             'por nodo; no se ha consultado ninguna fuente externa.', '']
    for g in suspicious(groups, n):
        lines += [f"## {g['unit']}", '',
                  f"{g['n_members']} nodos · extensión máxima {g['extent_m']:.1f} m · {g['ramas']} ramas "
                  f"(sin tramos internos) · clases: {', '.join(g['clases']) or '-'} · "
                  f"semáforo: {'sí' if g['semaforo'] else 'no'}", '',
                  '| unidad | nodo OSM | clase máx. | ramas del nodo | enlace |', '|---|---|---|---|---|']
        for u in g['members']:
            r = by_unit[u]
            lines.append(f"| {u} | {r['node']} | {r['tipo_via']} | {r['ramas']} | "
                         f"https://www.openstreetmap.org/node/{r['node']} |")
        lines += ['', 'Distancias entre nodos (m): '
                  + '; '.join(f"{by_unit[a]['node']}–{by_unit[b]['node']}: {_distance(by_unit[a], by_unit[b]):.1f}"
                              for i, a in enumerate(g['members']) for b in g['members'][i + 1:]
                              if _distance(by_unit[a], by_unit[b]) < GROUP_RADIUS_M), '',
                  'Vías de calzada (tramos externos): '
                  + '; '.join(f"{w} ({ways[str(w)].get('name', 'sin nombre')}, {ways[str(w)].get('highway')}, "
                              f"clase {road_group(ways[str(w)].get('highway'))})" for w in g['external_ways']), '']
    return '\n'.join(lines) + '\n'
