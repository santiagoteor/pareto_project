"""Stage 1: offline, complete-tour biobjective oracle. No search or HTTP.

The catalogue deliberately accepts only registered complete-tour contexts.
Individual archived legs are evidence, not permission to splice new tours.
"""
from __future__ import annotations

import copy
import hashlib
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass
from portable_runtime import Path

from bootstrap import DATA
ROOT = Path(DATA)

from context_history import CorridorContext, EventGroups, evaluate_solution
from osrm_index import IntervalIndex, evaluator_for_mode, fingerprint,canonical
from solution_collection import delivery_order_identity, physical_identity

MODE_GROUP = {"driving": "motorised", "cycling": "cycling", "walking": "pedestrian"}


def read(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def sha(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def metres(a, b):
    x = math.radians(a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2))
    return 6371008.8 * math.hypot(x, math.radians(a[1] - b[1]))


@dataclass(frozen=True)
class TourReference:
    path_id: str
    order: tuple[int, ...]  # original instance's one-based client indices


@dataclass(frozen=True)
class Candidate:
    id: str
    scenario: str
    mode: str
    instance_sha256: str
    tours: tuple[TourReference, ...]
    routing_identity_namespace: str | None = None


@dataclass(frozen=True)
class Rules:
    capacity: float
    preparation_min: float
    service_min: float
    maximum_duration_min: float
    cost_per_km: float
    labor_per_hour: float


class PathCatalogue:
    """In-memory complete-tour contracts, separated by instance and profile.

    Frozen hashes cover raw geometry, annotations, service/shape waypoint maps,
    partial endpoints and snaps. Lookups return defensive copies. Reusing a leg
    for another order is explicitly unsupported until complete-tour validation.
    """
    def __init__(self):
        self._entries = {}

    def register(self, scenario, mode, order, body, source, profile, expected_snaps=None,
                 routing_identity_namespace=None, order_evidence=None):
        body = copy.deepcopy(body)
        archived = read(source)
        archived = archived.get("payload", archived)
        if fingerprint(archived) != fingerprint(body):
            raise ValueError("Path body differs from its archived complete-tour evidence")
        if order_evidence is None:
            raise ValueError("An archived order/quantity record is required")
        record_path, tour_index = order_evidence
        record = read(record_path)
        summary = record.get("summary", record)
        record_tours = record.get("routes", record.get("tour_details"))
        archived_tour = record_tours[tour_index]
        archived_order = archived_tour.get("order", archived_tour.get("customer_indices"))
        if summary["mode"] != mode or list(order) != archived_order or Path(archived_tour["raw_file"]).name != Path(source).name:
            raise ValueError("Path does not match the archived delivery order/profile")
        if summary.get("scenario_id", scenario) != scenario:
            raise ValueError("Archived scenario mismatch")
        indices = body.get("service_waypoint_indices", list(range(len(body["waypoints"]))))
        snaps = [body["waypoints"][i]["location"] for i in indices]
        contract = dict(scenario=scenario, mode=mode, order=list(order), profile=profile,
                        body_sha256=fingerprint(body), service_snaps=snaps,
                        instance_sha256=summary["instance_sha256"],
                        routing_identity_namespace=routing_identity_namespace or profile)
        key = fingerprint(contract)
        entry = dict(contract, body=body, sources=[str(source)],
                     source_sha256=sha(source), expected_snaps=copy.deepcopy(expected_snaps or snaps),
                     order_sources=[dict(path=str(record_path), sha256=sha(record_path), tour_index=tour_index)])
        if key in self._entries:
            if str(source) not in self._entries[key]["sources"]:
                self._entries[key]["sources"].append(str(source))
            if entry["order_sources"][0] not in self._entries[key]["order_sources"]:
                self._entries[key]["order_sources"].append(entry["order_sources"][0])
        else:
            self._entries[key] = entry
        return TourReference(key, tuple(order))

    def resolve(self, candidate, reference):
        e = self._entries.get(reference.path_id)
        if e is None:
            raise ValueError("Path outside the bounded verified complete-tour catalogue")
        if (candidate.scenario, candidate.mode, list(reference.order)) != (e["scenario"], e["mode"], e["order"]):
            raise ValueError("Incompatible scenario, profile or service order; no path splicing allowed")
        if candidate.instance_sha256 != e["instance_sha256"]:
            raise ValueError("Catalogue instance hash mismatch")
        if (candidate.routing_identity_namespace or e["profile"]) != e["routing_identity_namespace"]:
            raise ValueError("Routing identity namespace mismatch")
        if fingerprint(e["body"]) != e["body_sha256"]:
            raise ValueError("Catalogue body integrity failure")
        return copy.deepcopy(e)

    def manifest(self):
        return {k: {n: v for n, v in e.items() if n != "body"} for k, e in self._entries.items()}


class HistoricalOracle:
    def __init__(self, support, history, events, options, index, profiles, memoize_visits=False):
        self.support = Path(support)
        self.context = CorridorContext(self.support, Path(history), options)
        self.events = EventGroups(read(events))
        self.index = IntervalIndex(index, read_only=True)
        if memoize_visits:
            def remember_only(namespace,signature,payload,provenance):
                self.index._remember((namespace,fingerprint(signature)),(canonical(signature),payload))
                self.index.stats['canonical_computations_cached_in_memory']+=1
            self.index.put=remember_only
        self.evaluators = {m: evaluator_for_mode(self.support, Path(history), m, self.index, profiles,
                                                self.context.ev) for m in MODE_GROUP}
        self.ledger_cache = {}
        self.calls = Counter()
        self.visit_memo = {}
        if memoize_visits:
            for mode,ev in self.evaluators.items():
                original=ev.visits
                def cached_visits(ledger,mode=mode,original=original):
                    key=(mode,id(ledger));saved=self.visit_memo.get(key)
                    if saved is not None and saved[0] is ledger:
                        self.calls['visit_cache_hits']+=1;return saved[1]
                    result=original(ledger);self.calls['authoritative_visit_calls']+=1
                    self.visit_memo[key]=(ledger,result);return result
                ev.visits=cached_visits
        paths = [events, index] + [p for p in self.support.iterdir() if p.is_file()]
        self.data_hashes = {str(p): sha(p) for p in paths}

    def ledger(self, mode, entry):
        key = (mode, entry["profile"], entry["body_sha256"])
        self.calls["ledger_requests"] += 1
        if key not in self.ledger_cache:
            self.calls["complete_tour_evaluations"] += 1
            self.ledger_cache[key] = self.evaluators[mode].geometry_ledger(entry["body"], entry["body_sha256"])
        else:
            self.calls["complete_tour_cache_hits"] += 1
        return self.ledger_cache[key]

    def close(self):
        self.index.close()


class CandidateEvaluator:
    def __init__(self, catalogue, oracle, clients, instance_hash, rules, tolerance, cost_function):
        self.catalogue, self.oracle = catalogue, oracle
        self.clients, self.instance_hash = copy.deepcopy(clients), instance_hash
        self.rules, self.tolerance, self.cost_function = rules, tolerance, cost_function
        self._path_inputs = {}

    def evaluate(self, candidate, required_customers=None,compact=False):
        if candidate.mode not in MODE_GROUP or candidate.instance_sha256 != self.instance_hash:
            raise ValueError("Instance or mode mismatch")
        rules = self.rules
        if any(not math.isfinite(float(v)) or float(v) < 0 for v in (
                rules.capacity, rules.preparation_min, rules.service_min,
                rules.maximum_duration_min, rules.cost_per_km, rules.labor_per_hour)):
            raise ValueError("Nonfinite/negative model parameter")
        if any(not math.isfinite(float(c["Demand"])) or float(c["Demand"]) <= 0 for c in self.clients):
            raise ValueError("Invalid customer demand")
        orders = [list(t.order) for t in candidate.tours]
        flat = [i for r in orders for i in r]
        required = list(range(1, len(self.clients) + 1)) if required_customers is None else list(required_customers)
        if not required or len(set(required)) != len(required) or any(i < 1 or i > len(self.clients) for i in required):
            raise ValueError("Invalid required customer scope")
        integrity = bool(orders) and Counter(flat) == Counter(required)
        if not integrity:
            raise ValueError("Missing/repeated customer or empty candidate")
        if any(not r for r in orders):
            raise ValueError("Empty tour")
        entries=[]
        for t in candidate.tours:
            key=(candidate.scenario,candidate.mode,candidate.instance_sha256,candidate.routing_identity_namespace,t.path_id,t.order)
            if key not in self._path_inputs:self._path_inputs[key]=self.catalogue.resolve(candidate,t)
            entries.append(self._path_inputs[key])
        ev = self.oracle.evaluators[candidate.mode]
        if any(e["profile"] != ev.namespace for e in entries):
            raise ValueError("Profile/data namespace mismatch")
        loads = [sum(float(self.clients[i - 1]["Demand"]) for i in r) for r in orders]
        tours, ledgers, bodies = [], [], []
        total_distance = travel_s = 0.
        for order, entry, load in zip(orders, entries, loads):
            body = entry["body"]
            route = body["routes"][0]
            if body.get("code") != "Ok" or len(body["routes"]) != 1:
                raise ValueError("A single selected OSRM route is required")
            indices = body.get("service_waypoint_indices", list(range(len(body["waypoints"]))))
            if len(indices) != len(order) + 2 or indices != sorted(set(indices)) or indices[0] != 0 or indices[-1] != len(body["waypoints"]) - 1:
                raise ValueError("Invalid service/shape waypoint contract")
            if len(route["legs"]) != len(body["waypoints"]) - 1:
                raise ValueError("Incomplete complete-tour leg context")
            expected_legs = [i - 1 for i in indices[1:]]
            if body.get("service_leg_indices", expected_legs) != expected_legs:
                raise ValueError("Inconsistent service leg boundaries")
            snapped = [body["waypoints"][i]["location"] for i in indices]
            if len(snapped) != len(entry["expected_snaps"]) or any(metres(a, b) > self.tolerance["service_coordinate_quantization_m"] for a, b in zip(snapped, entry["expected_snaps"])):
                raise ValueError("Frozen service snapping identity changed")
            if metres(snapped[0], snapped[-1]) > self.tolerance["service_coordinate_quantization_m"]:
                raise ValueError("Tour does not return to its frozen depot service point")
            for leg in route["legs"]:
                ann = leg["annotation"]
                if len(ann["nodes"]) != len(ann["distance"]) + 1 or any(not math.isfinite(d) or d < 0 for d in ann["distance"]):
                    raise ValueError("Malformed directed annotation interval")
            if any(not math.isfinite(route[k]) or route[k] < 0 for k in ("distance", "duration")):
                raise ValueError("Nonfinite/negative route metrics")
            ledger = self.oracle.ledger(candidate.mode, entry)
            annotation_m = sum(sum(l["annotation"]["distance"]) for l in route["legs"])
            if abs(sum(p["osrm_m"] for p in ledger) - annotation_m) > self.tolerance["length_conservation_m"]:
                raise ValueError("Spatial ledger length not conserved")
            if abs(annotation_m - route["distance"]) > max(2., .001 * route["distance"]):
                raise ValueError("Annotation versus OSRM route distance discrepancy")
            duration = route["duration"] / 60 + len(order) * rules.service_min + rules.preparation_min
            tours.append(dict(order=order, load_packages=load, duration_min=duration,
                              capacity_compliant=load <= rules.capacity + 1e-8,
                              duration_compliant=duration <= rules.maximum_duration_min + self.tolerance["duration_min"],
                              path_id=entry["body_sha256"], distance_m=route["distance"],
                              annotated_distance_m=annotation_m,
                              postal_snap_distances_m=[body["waypoints"][i].get("distance") for i in indices],
                              service_snaps=snapped, pushing_bike_m=(sum(s["distance"] for l in route["legs"] for s in l["steps"] if s.get("mode") == "pushing bike")
                                                                   if all("steps" in l for l in route["legs"]) else None),
                              pushing_bike_measurement_available=all("steps" in l for l in route["legs"])))
            total_distance += route["distance"]
            travel_s += route["duration"]
            ledgers.append(ledger)
            bodies.append(body)
        total_min = travel_s / 60 + len(flat) * rules.service_min + len(tours) * rules.preparation_min
        dc, lc, cost = self.cost_function(distance_km=total_distance / 1000, total_duration_min=total_min,
                                         route_count=len(tours), route_start_time_per_route_min=rules.preparation_min,
                                         cost_per_km=rules.cost_per_km, labor_cost_per_hour=rules.labor_per_hour)
        history = ev.evaluate_solution(ledgers, "reference", "2024-2025")
        annotated = sum(sum(p["osrm_m"] for p in ll) for ll in ledgers)
        accepted = sum(history["lengths_m"].get(k, 0.) for k in ("corridor", "intersection"))
        summary = dict(id=candidate.id, mode=candidate.mode, packages=sum(loads), tours=len(tours),
                       distance_km=total_distance / 1000, total_duration_min=total_min, cost_eur=cost,
                       instance_sha256=self.instance_hash, annotated_distance_m=annotated,
                       spatial_coverage_fraction=accepted / annotated, historical=history,
                       delivery_order_identity=delivery_order_identity(candidate.mode, orders, self.clients),
                       physical_identity=physical_identity(candidate.mode, orders, bodies, self.clients,
                                                           candidate.routing_identity_namespace or ev.namespace))
        row, detail = evaluate_solution(summary, dict(routes=[dict(ledger=ll) for ll in ledgers]), self.oracle.context, self.oracle.events)
        valid, invalid = row["corridor"]["evaluable_traversal_m"], row["corridor"]["invalid_denominator_m"]
        residual = annotated - valid - invalid - row["intersection_supported_m"] - row["unassociated_context_m"]
        if abs(residual) > self.tolerance["length_conservation_m"]:
            raise ValueError("Four-way length partition not conserved")
        result=dict(candidate_id=candidate.id, scenario=candidate.scenario, mode=candidate.mode,
                    evaluation_scope="complete_solution" if required_customers is None else "explicit_customer_subset",
                    cost=dict(total_eur=cost, distance_eur=dc, labor_eur=lc),
                    linear_observed_index=row["corridor"]["linear_observed_proxy_events_per_year"][MODE_GROUP[candidate.mode]],
                    full_route_index=None, objective_is_partial=True, nodal=row["nodal"],
                    feasibility=dict(operational_constraints=all(t["capacity_compliant"] and t["duration_compliant"] for t in tours),
                                     delivery_integrity=integrity, delivered_packages=sum(loads),
                                     physical_access_legal_or_loaded_cargo_certified=False),
                    lengths=dict(annotated_m=annotated, valid_linear_m=valid, invalid_denominator_m=invalid,
                                 intersection_m=row["intersection_supported_m"], unassociated_m=row["unassociated_context_m"],
                                 strict_m=row["strict_supported_m"], contextual_m=row["context_corridor_m"]+row["intersection_supported_m"],
                                 residual_m=residual, route_reported_m=total_distance),
                    historical=row, historical_base=history, association_detail=detail, tours=tours,
                    provenance=dict(instance_sha256=self.instance_hash, profile_namespace=ev.namespace,
                                    routing_identity_namespace=candidate.routing_identity_namespace or ev.namespace,
                                    catalogue_paths=[t.path_id for t in candidate.tours],
                                    data_sha256=self.oracle.data_hashes))
        # Input bodies are immutable, verified once per exact path contract.
        # Public results must not expose references into those bodies or the
        # canonical visit memo (e.g. service coordinates / gate-pair lists).
        result['association_unit_lengths_m']=dict(detail['corridor_traversal_m'])
        if compact:
            result.pop('historical_base');result.pop('association_detail')
        return copy.deepcopy(result)
