"""Corridor covariates from the OSM tags of the segments linked to each U2 corridor.

No geometry is rebuilt here: lengths are the overlap_m values stored in relations.json.
longitud_km is reference_km minus the metres that lie inside an intersection circle (see
rates/lengths.py); it is the length used by the models.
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


def reference_features(unit, segment_tags, segment_lengths, unit_relations):
    """Covariates of a corridor from its original reference segments (not its lineage relations).

    Used only to impute corridors outside the fit. segment_lengths: {segment id: metres};
    unit_relations: the relations rows of this corridor.
    Returns None when no reference segment carries a highway tag.
    """
    highways = defaultdict(float)
    oneway_length = length = 0.0
    for segment in unit.get('reference_segments') or []:
        tags = segment_tags.get(segment)
        if not tags or not tags.get('highway'):
            continue
        metres = segment_lengths.get(segment, 0.0)
        length += metres
        highways[tags['highway']] += metres
        if tags.get('oneway') in ONEWAY_VALUES:
            oneway_length += metres
    if not highways:
        return None
    highway = _dominant(highways)
    cycleway = any(r['status'] != 'rejected' and segment_tags[r['segment']].get('highway') == 'cycleway'
                   for r in unit_relations)
    return dict(highway=highway, tipo_via=road_group(highway), oneway=int(length > 0 and oneway_length > length / 2),
                carril_bici=int(cycleway))


def corridor_features(units, segment_tags, relations, overlap=None):
    """One record per corridor.

    units: unit property dicts. segment_tags: {segment id: OSM tags}.
    relations: rows with segment, unit, status and overlap_m.
    overlap: {corridor id: metres of axis inside an intersection circle}; subtracted
    from reference_km to give longitud_km.
    """
    overlap = overlap or {}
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
        shared = overlap.get(unit['id'], 0.0)
        longitud = (km - shared / 1000) if km and km > 0 else km
        exclusion = None
        if not km or km <= 0:
            exclusion = 'reference_km_nulo_o_cero'
        elif longitud <= 1e-9:
            exclusion = 'longitud_solapada_con_cruce'
        elif not highway:
            exclusion = 'sin_segmentos_lineage'
        elif group == OTHER_GROUP:
            exclusion = 'tipo_de_via_otro'
        result.append(dict(
            unit=unit['id'], reference_km=km, solape_cruce_m=shared, longitud_km=longitud, highway=highway,
            tipo_via=group,
            oneway=int(length > 0 and oneway_length > length / 2),
            carril_bici=int(cycleway), maxspeed=speed, limite_30=limit,
            limite_rellenado=filled, denominator_valid=bool(unit.get('denominator_valid')),
            exclusion=exclusion,
        ))
    return result
