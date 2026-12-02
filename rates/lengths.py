"""Corridor length without the metres that belong to an intersection circle.

reference_km is the corridor axis inside the corridor polygon, and the polygon only
loses the circles of junctions with the same literal level signature. Where a junction
of another signature (or any other overlap) has a circle over the axis, those metres
are also intersection metres. longitud_km removes them, so that each metre of the
network is either corridor or intersection.
"""
from shapely.geometry import Point, shape
from shapely.ops import transform, unary_union

from rates.junctions import load_segments, projector

CIRCLE_RADIUS_M = 10.0  # the intersection circle used by the support build


def junction_overlaps(unit_features, axis_features, segments, project=None, radius=CIRCLE_RADIUS_M):
    """{corridor id: axis metres inside its own polygon and inside a junction circle}.

    unit_features / axis_features: features of units.geojson and axes.geojson;
    segments: dicts as returned by junctions.load_segments. Only corridors with
    some overlap appear in the result.
    """
    project = project or projector()
    props = {f['properties']['id']: f['properties'] for f in unit_features}
    nodes = {str(p['nodes'][0]) for p in props.values() if p['type'] == 'intersection'}
    position = {}
    for segment in segments:
        for node, (lon, lat) in zip(segment['nodes'], segment['coords']):
            if str(node) in nodes:
                position[str(node)] = project(lon, lat)
    circles = unary_union([Point(position[n]).buffer(radius) for n in nodes if n in position])
    polygon = {f['properties']['id']: transform(project, shape(f['geometry']))
               for f in unit_features if f['properties']['type'] == 'corridor' and not shape(f['geometry']).is_empty}
    result = {}
    for feature in axis_features:
        unit = feature['properties']['unit']
        if unit not in polygon or props[unit]['type'] != 'corridor':
            continue
        axis = transform(project, shape(feature['geometry']))
        metres = axis.intersection(polygon[unit]).intersection(circles).length
        if metres > 1e-6:
            result[unit] = metres
    return result


def load_overlaps(support_dir, read):
    """junction_overlaps from the support folder (units.geojson, axes.geojson, segments.geojson)."""
    return junction_overlaps(read(support_dir / 'units.geojson')['features'],
                             read(support_dir / 'axes.geojson')['features'],
                             load_segments(read(support_dir / 'segments.geojson')['features']))
