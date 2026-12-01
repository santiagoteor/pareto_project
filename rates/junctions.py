"""Intersection covariates from the OSM segments that end at each junction node.

branches (ramas) = distinct OSM ways of a road class with a segment end at the node.
A street that runs through the node is a single way, so it counts once; the number
of segment ends (ramas_extremos) is kept only for a sensitivity analysis.
"""
from collections import defaultdict

from pyproj import Transformer
from shapely.geometry import LineString, Point
from shapely.strtree import STRtree

from rates.features import ROAD_GROUPS, road_group

# From highest to lowest class.
CLASS_ORDER = ('principal', 'conexion', 'local', 'calmada')
BRANCH_HIGHWAYS = frozenset(value for values in ROAD_GROUPS.values() for value in values)
SIGNAL_RADIUS_M = 30.0
VARIABLES = ('ramas_4mas', 'principal', 'conexion', 'calmada', 'semaforo')
MIN_BRANCHES = 3


def projector():
    """(lon, lat) -> metres in ETRS89 / UTM 31N, the project's working projection."""
    return Transformer.from_crs(4326, 25831, always_xy=True).transform


def junction_features(units, segments, project=None, branch_key='ramas'):
    """One record per intersection unit.

    units: unit property dicts. segments: dicts with way, nodes, tags and coords
    ((lon, lat) pairs aligned with nodes). branch_key selects which branch count
    decides exclusion and ramas_4mas ('ramas' or 'ramas_extremos').
    """
    project = project or projector()
    junctions = [u for u in units if u['type'] == 'intersection']
    wanted = {str(n) for u in junctions for n in u['nodes']}
    position, ends = {}, defaultdict(list)
    signals = []
    for segment in segments:
        nodes = [str(n) for n in segment['nodes']]
        tags = segment['tags']
        points = [project(lon, lat) for lon, lat in segment['coords']]
        for node, point in zip(nodes, points):
            if node in wanted:
                position[node] = point
        if tags.get('crossing') == 'traffic_signals' and len(points) > 1:
            signals.append(LineString(points))
        if tags.get('highway') in BRANCH_HIGHWAYS:
            for node in (nodes[0], nodes[-1]):
                if node in wanted:
                    ends[node].append(segment)
    tree = STRtree(signals)
    result = []
    for unit in junctions:
        if len(unit['nodes']) != 1:
            raise ValueError('One node per intersection expected: ' + unit['id'])
        node = str(unit['nodes'][0])
        if node not in position:
            raise ValueError('Intersection node without coordinates: ' + unit['id'])
        point = Point(position[node])
        branches = ends[node]
        classes = [road_group(s['tags']['highway']) for s in branches]
        kind = min(classes, key=CLASS_ORDER.index) if classes else None
        counts = dict(ramas=len({s['way'] for s in branches}), ramas_extremos=len(branches))
        n = counts[branch_key]
        signal = any(signals[i].distance(point) <= SIGNAL_RADIUS_M
                     for i in tree.query(point, predicate='dwithin', distance=SIGNAL_RADIUS_M + 1))
        result.append(dict(
            unit=unit['id'], node=node, x=point.x, y=point.y, **counts, tipo_via=kind,
            ramas_4mas=int(n >= 4), semaforo=int(signal),
            rotonda=int(any(s['tags'].get('junction') == 'roundabout' for s in branches)),
            exclusion=None if n >= MIN_BRANCHES else 'ramas_2_o_menos',
        ))
    return result


def load_segments(features):
    """Segment dicts from the features of segments.geojson."""
    return [dict(way=f['properties']['way'], nodes=f['properties']['nodes'], tags=f['properties']['tags'],
                 coords=f['geometry']['coordinates']) for f in features]
