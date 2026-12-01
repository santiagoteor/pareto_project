"""Corridor accident mass by participation group and year, with per-event unit weights.

A single assignment is used per run: the frozen cascade weights when that inventory
is present in the repository, otherwise the confirmed assignments of the events file.
"""
import csv
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

GROUPS = ('motorised', 'cycling', 'pedestrian')
YEARS = (2024, 2025)
CASCADE = 'cascada'
CURRENT = 'asignacion_actual'


def current_weights(events):
    """{event_id: {unit: weight}}; unassigned events get an empty mapping."""
    result = {}
    for event in events:
        unit = event['spatial_assignment']['unit']
        result[event['event_id']] = {unit: Fraction(1)} if unit is not None else {}
    return result


def cascade_weights(events, path):
    """Weights from EVENT_WEIGHTS.csv (event_id, unit, numerator, denominator)."""
    result = {event['event_id']: {} for event in events}
    with Path(path).open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            event_id = row['event_id']
            if event_id not in result:
                raise ValueError('Weight for an unknown accident: ' + event_id)
            if row['unit'] in result[event_id]:
                raise ValueError('Duplicate accident-unit weight: ' + event_id)
            result[event_id][row['unit']] = Fraction(int(row['numerator']), int(row['denominator']))
    return result


def check_weights(weights):
    """Each event carries total weight 1 (assigned) or 0 (left out)."""
    for event_id, units in weights.items():
        if any(w <= 0 for w in units.values()) or sum(units.values(), Fraction()) not in (0, 1):
            raise ValueError('Weights must add to 1 or be empty: ' + event_id)


def load_weights(events, cascade_path):
    path = Path(cascade_path)
    source = CASCADE if path.is_file() else CURRENT
    weights = cascade_weights(events, path) if source == CASCADE else current_weights(events)
    check_weights(weights)
    return source, weights


def corridor_counts(events, weights, corridor_ids, years=YEARS):
    """{(unit, year, group): mass}. Groups overlap and must not be summed together."""
    corridor_ids = set(corridor_ids)
    counts = defaultdict(Fraction)
    seen = set()
    for event in events:
        event_id = event['event_id']
        if event_id in seen:
            raise ValueError('Duplicate accident identity: ' + event_id)
        seen.add(event_id)
        year = int(event['year'])
        if year not in years:
            continue
        for unit, weight in weights[event_id].items():
            if unit not in corridor_ids:
                continue
            for group in GROUPS:
                if event['participation'][group]:
                    counts[unit, year, group] += weight
    return counts
