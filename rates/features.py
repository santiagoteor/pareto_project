"""Corridor covariates from the OSM tags of the segments linked to each U2 corridor.

No geometry is rebuilt: lengths are the overlap_m values stored in relations.json.
"""
from collections import defaultdict

ROAD_GROUPS = {
    'principal': ('primary', 'trunk', 'secondary', 'primary_link', 'trunk_link', 'secondary_link'),
    'conexion': ('tertiary', 'tertiary_link'),
    'local': ('residential', 'service', 'unclassified'),
    'calmada': ('living_street', 'pedestrian'),
}
REFERENCE_GROUP = 'local'
OTHER_GROUP = 'otro'
# Value of limite_30 when no lineage segment carries a maxspeed.
LIMIT_FILL = {'local': 1, 'calmada': 1, 'principal': 0, 'conexion': 0}
ONEWAY_VALUES = ('yes', '-1', 'true')


def road_group(highway):
    for group, values in ROAD_GROUPS.items():
        if highway in values:
            return group
    return OTHER_GROUP


def parse_speed(value):
    """Numeric km/h maxspeed; anything else counts as missing."""
    try:
        return float(str(value).strip())
    except ValueError:
        return None


def _dominant(lengths):
    """Key with the largest length; ties broken by key order so reruns agree."""
    return min(lengths, key=lambda k: (-lengths[k], str(k))) if lengths else None


def corridor_features(units, segment_tags, relations):
    """One record per corridor.

    units: unit property dicts. segment_tags: {segment id: OSM tags}.
    relations: rows with segment, unit, status and overlap_m.
    """
    by_unit = defaultdict(list)
    for r in relations:
        by_unit[r['unit']].append(r)
    result = []
    for unit in units:
        if unit['type'] != 'corridor':
            continue
        highways = defaultdict(float)
        speeds = defaultdict(float)
        length = oneway_length = 0.0
        cycleway = False
        for r in by_unit[unit['id']]:
            tags = segment_tags[r['segment']]
            if tags.get('highway') == 'cycleway' and r['status'] != 'rejected':
                cycleway = True
            if r['status'] != 'lineage':
                continue
            metres = r['overlap_m']
            length += metres
            if tags.get('highway'):
                highways[tags['highway']] += metres
            if tags.get('oneway') in ONEWAY_VALUES:
                oneway_length += metres
            speed = parse_speed(tags.get('maxspeed'))
            if speed is not None:
                speeds[speed] += metres
        highway = _dominant(highways)
        group = road_group(highway) if highway else OTHER_GROUP
        speed = _dominant(speeds)
        if speed is not None:
            limit, filled = int(speed <= 30), False
        else:
            limit = LIMIT_FILL.get(group)
            filled = limit is not None
        km = unit.get('reference_km')
        exclusion = None
        if not km or km <= 0:
            exclusion = 'reference_km_nulo_o_cero'
        elif not highway:
            exclusion = 'sin_segmentos_lineage'
        elif group == OTHER_GROUP:
            exclusion = 'tipo_de_via_otro'
        result.append(dict(
            unit=unit['id'], reference_km=km, highway=highway, tipo_via=group,
            oneway=int(length > 0 and oneway_length > length / 2),
            carril_bici=int(cycleway), maxspeed=speed, limite_30=limit,
            limite_rellenado=filled, denominator_valid=bool(unit.get('denominator_valid')),
            exclusion=exclusion,
        ))
    return result
