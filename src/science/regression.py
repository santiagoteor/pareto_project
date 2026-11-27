"""Offline archived regression, with writes restricted to the new Stage 1 area."""
import argparse
import csv
import json
import os
import sys
import time
from collections import Counter
from dataclasses import asdict
from portable_runtime import Path

from evaluator import (ROOT, Candidate, CandidateEvaluator, HistoricalOracle,
                       PathCatalogue, Rules, read, sha)

from bootstrap import DATA
HERE = Path(DATA)/'biobjective'


def setup(config):
    cfg = read(config)
    if (ROOT/'economic.json').exists():
        from glims_dependency import calculate_direct_route_operating_cost
        saved=read(ROOT/'economic.json');rules={m:Rules(**v) for m,v in saved['rules'].items()}
        return cfg,read(ROOT/cfg['method_options']),rules,calculate_direct_route_operating_cost
    glims = Path(os.environ.get("GLIMS_ROOT", cfg["glims_root"]))
    sys.path.insert(0, str(glims))
    from glims.common import constants
    from glims.common.cost_utils import calculate_direct_route_operating_cost, load_cost_parameters
    costs = load_cost_parameters(glims / "data/cost_parameters.csv")
    with (glims / "data/model_parameters.csv").open(encoding="utf-8-sig", newline="") as stream:
        models = {r["modelo"]: r for r in csv.DictReader(stream)}
    methods = read(ROOT / cfg["method_options"])
    modes = read(ROOT / "config/collection.json")["modes"]
    rules = {}
    for mode, m in modes.items():
        rules[mode] = Rules(float(models[m["model"]]["capacidad"]),
                            float(getattr(constants, m["preparation_constant"])),
                            constants.SERVICE_TIME_PER_STOP_MIN, constants.MAX_ROUTE_DURATION_MIN,
                            costs[m["cost_prefix"] + "_cost_per_km"], costs[m["cost_prefix"] + "_labor_cost_per_hour"])
    return cfg, methods, rules, calculate_direct_route_operating_cost


def original_records(cfg):
    o = cfg["original"]
    source, plans = ROOT / o["generation"], ROOT / o["plans"]
    expected = {r["id"]: r for r in read(ROOT / o["observed"] / "solutions.json")}
    instance = read(plans / "instance.json")
    instance_hash = sha(plans / "instance.json")
    plan_ids = {s["id"] for s in read(plans / "solutions.json")}
    for s in read(source / "solutions.json"):
        base = plans if s["id"] in plan_ids else source
        detail = read(base / (s["id"] + ".json"))
        tours = []
        for tour_index, t in enumerate(detail["routes"]):
            path = base / t["raw_file"]
            if not path.is_file():
                path = plans / t["raw_file"]
            tours.append((t["order"], read(path), path, None, (base / (s["id"] + ".json"), tour_index)))
        yield s, expected[s["id"]], instance["clients"], instance_hash, "original-8-61", tours


def harmonized_records(cfg):
    h = cfg["harmonized"]
    generation = ROOT / h["generation"]
    expected = {r["id"]: r for r in read(ROOT / h["observed"] / "solutions.json")}
    for s in read(generation / "full/solutions.json"):
        instance_path = ROOT / h["instances"] / (s["scenario_id"] + ".json")
        instance = read(instance_path)
        tours = []
        for tour_index, t in enumerate(s["tour_details"]):
            path = generation / t["raw_file"]
            tours.append((t["customer_indices"], read(path)["payload"], path,
                          [v["location"] for v in t["service_points"]],
                          (generation / "full" / s["scenario_id"] / (s["candidate_id"] + ".json"), tour_index)))
        yield s, expected[s["id"]], instance["clients"], sha(instance_path), s["scenario_id"], tours


def compare(expected, actual, tolerance, path="", errors=None):
    errors = [] if errors is None else errors
    if isinstance(expected, dict):
        if not isinstance(actual, dict):
            errors.append(dict(field=path, expected=expected, actual=actual))
        else:
            for k, v in expected.items():
                if k not in actual:
                    errors.append(dict(field=path + "/" + k, missing=True))
                else:
                    compare(v, actual[k], tolerance, path + "/" + k, errors)
    elif isinstance(expected, list):
        if not isinstance(actual, list) or len(expected) != len(actual):
            errors.append(dict(field=path, expected_length=len(expected), actual=actual))
        else:
            for i, (a, b) in enumerate(zip(expected, actual)):
                compare(a, b, tolerance, path + "/" + str(i), errors)
    elif isinstance(expected, (int, float)) and not isinstance(expected, bool):
        if not isinstance(actual, (int, float)) or abs(expected - actual) > tolerance:
            errors.append(dict(field=path, expected=expected, actual=actual))
    elif expected != actual:
        errors.append(dict(field=path, expected=expected, actual=actual))
    return errors


def protected_files(cfg):
    # Preservation inventory is confined to previous experimental/editorial outputs
    # and the frozen instances, not a general repository audit.
    dirs = [ROOT / "outputs", ROOT / "paper", ROOT / "src", ROOT / "config",
            ROOT.parent / "harmonized-instances"]
    files = [p for d in dirs for p in d.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    glims = Path(os.environ.get("GLIMS_ROOT", cfg["glims_root"]))
    files += [glims / p for p in ("data/model_parameters.csv", "data/cost_parameters.csv",
                                 "glims/common/cost_utils.py", "glims/common/constants.py")]
    return {str(p.resolve()): sha(p) for p in files}


def run(config=HERE / "config.json", limit=None):
    started = time.perf_counter()
    cfg = read(config)
    implementation_hashes = {p.name: sha(p) for p in list(HERE.glob("*.py")) + [Path(config)]}
    output = HERE / ("smoke" if limit else "validation")
    output.mkdir(exist_ok=True)
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", TEMP=str(output), TMP=str(output))
    from isolation import install_guard
    install_guard(HERE)
    def no_network(event, args):
        if event in ("socket.connect", "socket.connect_ex", "socket.getaddrinfo"):
            raise RuntimeError("Stage 1 is offline; routing/network is forbidden")
    sys.addaudithook(no_network)
    before = protected_files(cfg)
    print("Protected input hashes recorded:", len(before), flush=True)
    cfg, methods, rules, cost_function = setup(config)
    profiles = read(ROOT / cfg["profiles"])
    catalogue = PathCatalogue()
    results, discrepancies, candidates = [], [], []
    counts = Counter()
    metrics = {}
    for collection, iterator in (("original", original_records(cfg)), ("harmonized", harmonized_records(cfg))):
        settings = cfg[collection]
        observed = ROOT / settings["observed"]
        support = ROOT / settings["support"] if collection == "original" else observed / "support"
        events = ROOT / settings["events"] if collection == "original" else observed / "events_enriched.json"
        index = ROOT / settings["index"] if collection == "original" else observed / "osrm_u2.sqlite"
        oracle = HistoricalOracle(support, ROOT / cfg["history_root"], events,
                                  methods["context_history"], index, profiles)
        try:
            for number, (source, expected, clients, instance_hash, scenario, tours) in enumerate(iterator):
                if limit and number >= limit:
                    break
                refs = tuple(catalogue.register(scenario, source["mode"], order, body, path,
                                                oracle.evaluators[source["mode"]].namespace, snaps,
                                                source.get("profile_namespace"), order_evidence)
                             for order, body, path, snaps, order_evidence in tours)
                candidate = Candidate(source["id"], scenario, source["mode"], instance_hash, refs,
                                      source.get("profile_namespace"))
                candidates.append(asdict(candidate))
                evaluator = CandidateEvaluator(catalogue, oracle, clients, instance_hash,
                                                rules[candidate.mode], cfg["tolerances"], cost_function)
                try:
                    result = evaluator.evaluate(candidate)
                    observed_result = result["historical"]
                    checks = {k: v for k, v in expected.items() if k in observed_result and k != "generation"}
                    err = compare(checks, observed_result, cfg["tolerances"]["numerical_absolute"])
                    err += compare(source["instance_sha256"], instance_hash, 0, "instance_sha256")
                    err += compare({"total_eur": source["cost_eur"], "distance_eur": source["distance_cost_eur"],
                                    "labor_eur": source["labor_cost_eur"]}, result["cost"], cfg["tolerances"]["numerical_absolute"], "cost")
                    identity = source.get("delivery_order_identity", source.get("plan_identity"))
                    err += compare(identity, observed_result["delivery_order_identity"], 0, "plan_identity")
                    err += compare(source["physical_identity"], observed_result["physical_identity"], 0, "physical_identity")
                    err += compare(source["packages"], result["feasibility"]["delivered_packages"], 0, "packages")
                    err += compare(True, result["feasibility"]["operational_constraints"], 0, "feasibility")
                    # Keep whole saved nodal episodes, not only totals, in regression.
                    if collection == "harmonized":
                        assoc = read(observed / "associations" / (source["scenario_id"] + "-" + source["candidate_id"] + ".json"))
                        err += compare(assoc["visits"], result["historical_base"]["visits"], 0, "visits")
                        err += compare(assoc["traversal"], result["association_detail"], cfg["tolerances"]["numerical_absolute"], "associations")
                    else:
                        assoc = read(observed / "associations" / (source["id"] + ".json"))
                        err += compare(assoc, result["association_detail"], cfg["tolerances"]["numerical_absolute"], "associations")
                        err += compare({k: v for k, v in source["historical"].items() if k != "solution"},
                                       result["historical_base"], cfg["tolerances"]["numerical_absolute"], "base_history")
                    if err:
                        discrepancies.append(dict(collection=collection, id=source["id"], differences=err))
                    counts[collection + ":" + source["mode"]] += 1
                    results.append(dict(collection=collection, **{k: v for k, v in result.items()
                                                                 if k not in ("association_detail", "historical_base", "provenance")},
                                        provenance=dict(instance_sha256=instance_hash,
                                                        profile_namespace=result["provenance"]["profile_namespace"],
                                                        catalogue_paths=[r.path_id for r in refs])))
                except Exception as exc:
                    discrepancies.append(dict(collection=collection, id=source["id"], error=repr(exc)))
                if (number + 1) % 20 == 0:
                    print(collection, number + 1, "archived candidates replayed", flush=True)
            metrics[collection] = dict(index=oracle.index.summary(), complete_tour_cache=dict(oracle.calls),
                                       data_sha256=oracle.data_hashes)
        finally:
            oracle.close()
    domain = {}
    structure = Counter()
    for key, entry in catalogue._entries.items():
        group = entry["scenario"] + "|" + entry["mode"]
        d = domain.setdefault(group, dict(complete_tour_contexts=0, observed_service_pairs=set(),
                                          customer_indices=set(), maximum_customers_in_tour=0))
        d["complete_tour_contexts"] += 1
        d["customer_indices"].update(entry["order"])
        d["maximum_customers_in_tour"] = max(d["maximum_customers_in_tour"], len(entry["order"]))
        stops = [0] + entry["order"] + [0]
        d["observed_service_pairs"].update(zip(stops, stops[1:]))
        directed = Counter()
        body = entry["body"]
        structure["non_service_shaping_waypoints"] += len(body["waypoints"]) - len(entry["service_snaps"])
        for leg in body["routes"][0]["legs"]:
            ann = leg["annotation"]
            for u, v in zip(ann["nodes"], ann["nodes"][1:]):
                directed[(str(u), str(v))] += 1
        structure["repeated_directed_interval_occurrences"] += sum(v-1 for v in directed.values() if v > 1)
    for d in domain.values():
        clients = d.pop("customer_indices")
        pairs = d["observed_service_pairs"]
        allpairs = {(a, b) for a in clients | {0} for b in clients | {0} if a != b}
        d["missing_service_pairs"] = [list(x) for x in sorted(allpairs - pairs)]
        d["observed_service_pairs"] = [list(x) for x in sorted(pairs)]
        d["pairwise_composition_certified"] = False
        d["all_orders_or_partitions_covered"] = False
    changed = [p for p, h in before.items() if not Path(p).is_file() or sha(p) != h]
    numerical_failures = [r for r in discrepancies if "error" in r or
                          any(d.get("field") not in ("/physical_identity", "physical_identity") for d in r.get("differences", []))]
    report = dict(stage=1, approved_decision="DEC-029", counts=dict(counts), evaluated=len(results),
                  numerical_regression_passed=len(results) == 335 and not numerical_failures,
                  identity_regression_passed=not discrepancies,
                  discrepancies=discrepancies, preserved_files=len(before), modified_protected_files=changed,
                  network_requests=0, search_runs=0, exact_solver_runs=0,
                  minimum_coverage_constraint=None, nodal_added_to_objective=False, unknown_imputed=False,
                  elapsed_seconds=time.perf_counter() - started, tolerance=cfg["tolerances"],
                  python=sys.version, catalogue_contexts=len(catalogue._entries),
                  archive_structure=dict(structure),
                  implementation_sha256=implementation_hashes,
                  oracle_metrics=metrics, complete=not limit and len(results) == 335 and not discrepancies and not changed)
    for name, data in (("report.json", report), ("evaluations.json", results), ("candidates.json", candidates),
                       ("catalogue.json", catalogue.manifest()), ("catalogue_domain.json", domain),
                       ("preservation.json", before)):
        (output / name).write_text(json.dumps(data, indent=2, ensure_ascii=False, allow_nan=False), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("counts", "evaluated", "complete", "elapsed_seconds", "modified_protected_files")}, indent=2))
    if discrepancies:
        print(json.dumps(discrepancies[:2], indent=2)[:3500])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=HERE / "config.json")
    parser.add_argument("--limit", type=int, help="Small integration replay per collection; no routing")
    args = parser.parse_args()
    report = run(args.config, args.limit)
    sys.exit(1 if report["discrepancies"] or report["modified_protected_files"] else 0)
