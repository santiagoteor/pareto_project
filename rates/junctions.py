"""Intersection covariates from the OSM segments that end at each junction node.

Branches (ramas) are ends of road-class segments at the node, so a street that runs
through the node gives two. Segments of an area=yes way (pedestrian squares drawn as
polygons) are not traffic arms and are not counted. The number of distinct OSM ways
(vias) is kept only for a sensitivity analysis.

Several junction units (J-) of the same physical crossing are grouped into one
physical intersection (P-): nodes closer than 15 m that share a roadway way and the
same literal level signature, closed transitively. J- identifiers never change.
"""
import hashlib
import math
from collections import defaultdict

from pyproj import Transformer
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from rates.features import ROAD_GROUPS, road_group

# From highest to lowest class.
CLASS_ORDER = ('principal', 'conexion', 'local', 'calmada')
BRANCH_HIGHWAYS = frozenset(value for values in ROAD_GROUPS.values() for value in values)
SIGNAL_RADIUS_M = 30.0
GROUP_RADIUS_M = 15.0
VARIABLES = ('ramas_4mas', 'principal', 'conexion', 'calmada', 'semaforo')
MIN_BRANCHES = 3


def projector():
    """(lon, lat) -> metres in ETRS89 / UTM 31N, the project's working projection."""
    return Transformer.from_crs(4326, 25831, always_xy=True).transform


def is_branch(segment, count_area=False):
    tags = segment['tags']
    return tags.get('highway') in BRANCH_HIGHWAYS and (count_area or tags.get('area') != 'yes')


def _index(units, segments, project):
    """Node positions, segment ends at junction nodes and the traffic-signal geometries."""
    junctions = [u for u in units if u['type'] == 'intersection']
    wanted = {str(n) for u in junctions for n in u['nodes']}
    position, ends, signals = {}, defaultdict(list), []
    for segment in segments:
        nodes = [str(n) for n in segment['nodes']]
        points = [project(lon, lat) for lon, lat in segment['coords']]
        for node, point in zip(nodes, points):
            if node in wanted:
                position[node] = point
        if segment['tags'].get('crossing') == 'traffic_signals' and len(points) > 1:
            signals.append(LineString(points))
        if segment['tags'].get('highway') in BRANCH_HIGHWAYS:
            for node in (nodes[0], nodes[-1]):
                if node in wanted:
                    ends[node].append(segment)
    return junctions, position, ends, signals


def _near_signal(point, signals, tree):
    return any(signals[i].distance(point) <= SIGNAL_RADIUS_M
               for i in tree.query(point, predicate='dwithin', distance=SIGNAL_RADIUS_M + 1))


def junction_features(units, segments, project=None, branch_key='ramas', count_area=False):
    """One record per intersection unit.

    units: unit property dicts. segments: dicts with way, nodes, tags and coords
    ((lon, lat) pairs aligned with nodes). branch_key selects which count decides
    exclusion and ramas_4mas: 'ramas' (segment ends) or 'vias' (distinct ways).
    count_area=True also counts area=yes segments (the previous behaviour).
    """
    project = project or projector()
    junctions, position, ends, signals = _index(units, segments, project)
    tree = STRtree(signals)
    result = []
    for unit in junctions:
        if len(unit['nodes']) != 1:
            raise ValueError('One node per intersection expected: ' + unit['id'])
        node = str(unit['nodes'][0])
        if node not in position:
            raise ValueError('Intersection node without coordinates: ' + unit['id'])
        point = Point(position[node])
        branches = [s for s in ends[node] if is_branch(s, count_area)]
        classes = [road_group(s['tags']['highway']) for s in branches]
        counts = dict(ramas=len(branches), vias=len({s['way'] for s in branches}))
        n = counts[branch_key]
        result.append(dict(
            unit=unit['id'], node=node, x=point.x, y=point.y, **counts,
            ramas_con_area=sum(is_branch(s, True) for s in ends[node]),
            tipo_via=min(classes, key=CLASS_ORDER.index) if classes else None,
            ramas_4mas=int(n >= 4), semaforo=int(_near_signal(point, signals, tree)),
            rotonda=int(any(s['tags'].get('junction') == 'roundabout' for s in branches)),
            nivel=str(tuple(unit['signature'])),
            exclusion=None if n >= MIN_BRANCHES else 'ramas_2_o_menos',
        ))
    return result


def physical_id(members):
    digest = hashlib.sha256('|'.join(sorted(members)).encode('utf-8')).hexdigest()[:16]
    return 'P-' + digest


def physical_junctions(units, segments, project=None, radius=GROUP_RADIUS_M):
    """Junction features and their physical groups.

    Two junction units are linked when their nodes are closer than `radius`, they
    share at least one roadway way and they have the same literal level signature.
    Links are closed transitively. A group's branches are the road segment ends at
    its nodes, leaving out segments that join two different nodes of the group;
    its class is the highest among those branches and it has a signal if any
    member has one. Returns (features with a 'grupo' field, group records).
    """
    project = project or projector()
    features = junction_features(units, segments, project)
    signature = {u['id']: tuple(u['signature']) for u in units if u['type'] == 'intersection'}
    _, _, ends, _ = _index(units, segments, project)
    ways = {r['node']: {s['way'] for s in ends[r['node']] if is_branch(s)} for r in features}
    by_unit = {r['unit']: r for r in features}
    order = [r['unit'] for r in features]
    parent = {u: u for u in order}

    def find(u):
        while parent[u] != u:
            parent[u] = parent[parent[u]]
            u = parent[u]
        return u

    tree = STRtree([Point(by_unit[u]['x'], by_unit[u]['y']) for u in order])
    for i, u in enumerate(order):
        a = by_unit[u]
        for j in tree.query(Point(a['x'], a['y']), predicate='dwithin', distance=radius):
            v = order[int(j)]
            b = by_unit[v]
            if v <= u or math.dist((a['x'], a['y']), (b['x'], b['y'])) >= radius:
                continue
            if signature[u] == signature[v] and ways[a['node']] & ways[b['node']]:
                parent[find(v)] = find(u)
    members = defaultdict(list)
    for u in order:
        members[find(u)].append(u)

    groups = []
    for root in sorted(members, key=lambda r: sorted(members[r])):
        ids = sorted(members[root])
        rows = [by_unit[u] for u in ids]
        nodes = {r['node'] for r in rows}
        external = []
        for r in rows:
            for s in ends[r['node']]:
                if not is_branch(s):
                    continue
                a, b = str(s['nodes'][0]), str(s['nodes'][-1])
                if a != b and a in nodes and b in nodes:
                    continue  # internal link between two nodes of the group
                external += [s] * ((a == r['node']) + (b == r['node']))
        classes = sorted({road_group(s['tags']['highway']) for s in external}, key=CLASS_ORDER.index)
        n = len(external)
        points = [(r['x'], r['y']) for r in rows]
        groups.append(dict(
            unit=physical_id(ids), members=ids, nodes=[r['node'] for r in rows], n_members=len(ids),
            x=sum(p[0] for p in points) / len(points), y=sum(p[1] for p in points) / len(points),
            extent_m=max((math.dist(p, q) for p in points for q in points), default=0.0),
            ramas=n, vias=len({s['way'] for s in external}), clases=classes,
            tipo_via=classes[0] if classes else None, ramas_4mas=int(n >= 4),
            semaforo=int(any(r['semaforo'] for r in rows)), rotonda=int(any(r['rotonda'] for r in rows)),
            nivel=rows[0]['nivel'], exclusion=None if n >= MIN_BRANCHES else 'ramas_2_o_menos',
            external_ways=sorted({s['way'] for s in external}),
        ))
    lookup = {u: g['unit'] for g in groups for u in g['members']}
    return [dict(r, grupo=lookup[r['unit']]) for r in features], groups


def group_counts(counts, groups):
    """Mass per (group id, year, accident group): the sum over the members' junction units."""
    owner = {u: g['unit'] for g in groups for u in g['members']}
    result = defaultdict(lambda: 0)
    for (unit, year, group), value in counts.items():
        if unit in owner:
            result[owner[unit], year, group] = result[owner[unit], year, group] + value
    return dict(result)


def load_segments(features):
    """Segment dicts from the features of segments.geojson."""
    return [dict(way=f['properties']['way'], nodes=f['properties']['nodes'], tags=f['properties']['tags'],
                 coords=f['geometry']['coordinates']) for f in features]
