# SPDX-License-Identifier: GPL-3.0-only
"""Conservative, profile-scoped capability contracts. Python standard library only."""

import argparse
import json
import math
from pathlib import Path

__version__ = "0.1.0"
EVIDENCE = {"source-reviewed", "candidate", "illustrative", "unknown"}
PARAMETER_UNITS = {"V", "mV", "A", "mA", "s", "ms", "us", "Hz", "kHz", "%", "degC", "degF", "deg", "rad", "bit/s", "kbit/s", "byte/s", "B/s"}
METRIC_DIMENSIONS = {"update_rate": "frequency", "data_age": "time", "latency": "time",
                     "bus_rate": "bandwidth", "bit_rate": "bandwidth"}
# Canonical dimension and multiplier. Unknown units match only by exact spelling.
UNITS = {"Hz": ("frequency", 1), "kHz": ("frequency", 1000),
         "s": ("time", 1), "ms": ("time", .001), "us": ("time", .000001),
         "A": ("current", 1), "mA": ("current", .001),
         "V": ("voltage", 1), "mV": ("voltage", .001),
         "rad": ("angle", 1), "deg": ("angle", math.pi / 180),
         "bit/s": ("bandwidth", 1), "kbit/s": ("bandwidth", 1000),
         "byte/s": ("bandwidth", 8), "B/s": ("bandwidth", 8)}


def _number(value):
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        return False
    try:
        return math.isfinite(value)
    except OverflowError:
        return False


def _result(errors):
    return {"valid": not errors, "errors": errors}


def _strings(value):
    return isinstance(value, list) and all(isinstance(item, str) and item for item in value)


def _attribute(value):
    if isinstance(value, (str, bool)):
        return True
    return _number(value) or _strings(value)


def _sources(record, allowed, path, errors):
    refs = record.get("source_ids")
    if not _strings(refs):
        errors.append(f"{path}.source_ids must be an array of nonempty strings")
    else:
        if len(refs) != len(set(refs)):
            errors.append(f"{path}.source_ids contains duplicate sources")
        if allowed is not None and set(refs) - set(allowed):
            errors.append(f"{path}.source_ids contains unknown sources")


def validate_registry(registry):
    """Validate the shared registry without modifying it."""
    errors = []
    if not isinstance(registry, dict):
        return _result(["registry must be an object"])
    if type(registry.get("schema_version")) is not int or registry["schema_version"] != 1:
        errors.append("registry.schema_version must be 1")
    for field in ("namespace", "policy"):
        if field in registry and not isinstance(registry[field], str):
            errors.append(f"registry.{field} must be a string")
    entries = registry.get("capabilities")
    if not isinstance(entries, list):
        return _result(errors + ["registry.capabilities must be an array"])
    seen = set()
    for entry in entries:
        if not isinstance(entry, dict) or not all(isinstance(entry.get(k), str) and entry[k] for k in ("id", "label", "category")):
            errors.append("each capability requires nonempty id, label and category")
            continue
        if entry["id"] in seen:
            errors.append(f"duplicate capability ID {entry['id']}")
        seen.add(entry["id"])
    metric_names = set()
    for definition in _records(registry.get("metric_definitions", []), "metric_definitions", errors):
        name, dimension = definition.get("name"), definition.get("dimension")
        if not isinstance(name, str) or not name or name in metric_names:
            errors.append("metric definitions require unique nonempty names")
        else:
            metric_names.add(name)
        if not isinstance(dimension, str) or not dimension:
            errors.append("metric definitions require a nonempty dimension")
        if isinstance(name, str) and name in METRIC_DIMENSIONS and dimension != METRIC_DIMENSIONS[name]:
            errors.append(f"canonical metric dimension cannot be changed for {name}")
    return _result(errors)


def load_registry(path):
    """Read and validate a registry. Raise ValueError for invalid content."""
    registry = json.loads(Path(path).read_text(encoding="utf-8-sig"))
    result = validate_registry(registry)
    if not result["valid"]:
        raise ValueError("; ".join(result["errors"]))
    return registry


def validate_parameters(parameters, source_ids=None):
    """Validate legacy parameter syntax. Unknown values/units retain their meaning."""
    errors = []
    if not isinstance(parameters, list):
        return _result(["parameters must be an array"])
    for index, param in enumerate(parameters):
        path = f"parameters[{index}]"
        if not isinstance(param, dict):
            errors.append(f"{path} must be an object")
            continue
        for key in ("name", "unit", "kind", "conditions"):
            if not isinstance(param.get(key), str) or (key != 'conditions' and not param[key]):
                errors.append(f"{path}.{key} must be a string")
        if isinstance(param.get("unit"), str) and param["unit"] not in PARAMETER_UNITS:
            errors.append(f"Unknown parameter unit {param['unit']}")
        if isinstance(param.get("name"), str):
            dimensions = {"voltage": {"V", "mV"}, "current": {"A", "mA"}, "duration": {"s", "ms", "us"}}
            quantity = next((token for token in reversed(param["name"].split("_")) if token in dimensions), None)
            if quantity and param.get("unit") not in dimensions[quantity]:
                errors.append(f"Parameter unit mismatch for {param['name']}")
        if "value" not in param:
            errors.append(f"{path}.value is required")
        value = param.get("value")
        unknown = isinstance(param.get("kind"), str) and "unknown" in param["kind"]
        if value is None and not unknown:
            errors.append(f"Unknown parameter {param.get('name')} requires an unknown kind")
        if value is not None and unknown:
            errors.append(f"Unknown parameter {param.get('name')} must have null value")
        if value is not None and not param.get("source_ids"):
            errors.append(f"Parameter {param.get('name')} requires a source")
        if value is not None and not _number(value):
            if not isinstance(value, list) or len(value) != 2 or not all(_number(v) for v in value):
                errors.append(f"{path}.value must be finite number, [min,max], or null")
            elif value[0] > value[1]:
                errors.append(f"{path}.value range is inverted")
        _sources(param, source_ids, path, errors)
        if _strings(param.get("source_ids")) and source_ids is not None and set(param["source_ids"]) - set(source_ids):
            errors.append(f"Unknown parameter source in {param.get('name')}")
    return _result(errors)


def _records(value, path, errors):
    if not isinstance(value, list):
        errors.append(f"{path} must be an array")
        return []
    if any(not isinstance(item, dict) for item in value):
        errors.append(f"{path} members must be objects")
    return [item for item in value if isinstance(item, dict)]


def _id(record, seen, path, errors):
    value = record.get("id")
    if not isinstance(value, str) or not value:
        errors.append(f"{path}.id must be nonempty string")
    elif value in seen:
        errors.append(f"duplicate ID {value}")
    else:
        seen.add(value)


def _evidence(record, allowed, path, errors):
    if not isinstance(record.get("evidence_status"), str) or record["evidence_status"] not in EVIDENCE:
        errors.append(f"{path}.evidence_status is invalid")
    _sources(record, allowed, path, errors)
    if record.get("evidence_status") == "source-reviewed" and not record.get("source_ids"):
        errors.append(f"{path} source-reviewed evidence requires sources")
    if not isinstance(record.get("conditions"), str):
        errors.append(f"{path}.conditions must be a string")


def validate_contract(contract, registry, source_ids=None):
    """Check structure, evidence references, limits and all profile references."""
    errors = list(validate_registry(registry)["errors"])
    if errors:
        return _result(errors)
    if not isinstance(contract, dict):
        return _result(errors + ["contract must be an object"])
    if type(contract.get("schema_version")) is not int or contract["schema_version"] != 1:
        errors.append("contract.schema_version must be 1")
    capability_ids = {entry.get("id") for entry in registry.get("capabilities", []) if isinstance(entry, dict)}
    metric_dimensions = dict(METRIC_DIMENSIONS)
    metric_dimensions.update({d["name"]: d["dimension"] for d in registry.get("metric_definitions", [])})
    seen = set()
    claim_ids = {}
    for direction in ("offers", "requests"):
        claims = _records(contract.get(direction), direction, errors)
        claim_ids[direction] = {c.get("id") for c in claims if isinstance(c.get("id"), str)}
        for claim in claims:
            path = f"{direction}.{claim.get('id', '?')}"
            _id(claim, seen, path, errors)
            if not isinstance(claim.get("capability"), str) or claim["capability"] not in capability_ids:
                errors.append(f"{path}.capability is unknown")
            if not isinstance(claim.get("endpoint"), str) or not claim["endpoint"]:
                errors.append(f"{path}.endpoint must be nonempty string")
            _evidence(claim, source_ids, path, errors)
            errors.extend(f"{path}.{e}" for e in validate_parameters(claim.get("parameters"), source_ids)["errors"])
            attrs = claim.get("attributes")
            if not isinstance(attrs, dict) or not all(_attribute(value) for value in attrs.values()):
                errors.append(f"{path}.attributes must contain scalar or string-array values")
            names = set()
            for metric in _records(claim.get("metrics"), path + ".metrics", errors):
                name = metric.get("name")
                if not isinstance(name, str) or not name or name in names:
                    errors.append(f"{path}.metrics requires unique nonempty names")
                elif isinstance(name, str):
                    names.add(name)
                for bound in ("minimum", "maximum"):
                    value = metric.get(bound)
                    if bound not in metric or value is not None and not _number(value):
                        errors.append(f"{path}.{name}.{bound} must be a finite number or null")
                    unit = metric.get("unit")
                    dimension = UNITS.get(unit, (unit, 1))[0] if isinstance(unit, str) else None
                    if _number(value) and value < 0 and dimension in {"frequency", "time", "bandwidth"}:
                        errors.append(f"{path}.{name}.{bound} must be nonnegative for {dimension}")
                lo, hi = metric.get("minimum"), metric.get("maximum")
                if _number(lo) and _number(hi) and lo > hi:
                    errors.append(f"{path}.{name} range is inverted")
                if not isinstance(metric.get("unit"), str) or not metric["unit"]:
                    errors.append(f"{path}.{name}.unit is required")
                elif isinstance(name, str) and name in metric_dimensions:
                    actual_dimension = UNITS.get(metric["unit"], (metric["unit"], 1))[0]
                    if actual_dimension != metric_dimensions[name]:
                        errors.append(f"{path}.{name}.unit must have dimension {metric_dimensions[name]}")
                if not isinstance(metric.get("mode"), str) or metric["mode"] not in {"guaranteed", "configurable", "unknown"}:
                    errors.append(f"{path}.{name}.mode is invalid")
                if not isinstance(metric.get("conditions"), str):
                    errors.append(f"{path}.{name}.conditions must be a string")
                _sources(metric, source_ids, path + "." + str(name), errors)
    profiles = _records(contract.get("operating_profiles"), "operating_profiles", errors)
    profile_ids = {p.get("id") for p in profiles if isinstance(p.get("id"), str)}
    for profile in profiles:
        path = f"profile.{profile.get('id', '?')}"
        _id(profile, seen, path, errors)
        _evidence(profile, source_ids, path, errors)
        if not isinstance(profile.get("label"), str) or not profile["label"]:
            errors.append(f"{path}.label is required")
        for field, direction in (("offer_ids", "offers"), ("request_ids", "requests")):
            refs = profile.get(field)
            if not _strings(refs) or len(refs) != len(set(refs)) or set(refs) - claim_ids[direction]:
                errors.append(f"{path}.{field} contains invalid, duplicate or dangling references")
    constraints = contract.get("constraints")
    if not isinstance(constraints, dict):
        return _result(errors + ["constraints must be an object"])
    for kind in ("exclusive_sets", "shared_resources"):
        for record in _records(constraints.get(kind), kind, errors):
            path = f"{kind}.{record.get('id', '?')}"
            _id(record, seen, path, errors)
            refs = record.get("profile_ids")
            if not _strings(refs) or len(refs) != len(set(refs)) or set(refs) - profile_ids:
                errors.append(f"{path}.profile_ids contains invalid, duplicate or dangling references")
                refs = []
            if kind == "exclusive_sets":
                if type(record.get("max_selected")) is not int or record["max_selected"] < 1:
                    errors.append(f"{path}.max_selected must be a positive integer")
            else:
                if not _number(record.get("capacity")) or record["capacity"] < 0:
                    errors.append(f"{path}.capacity must be nonnegative finite number")
                usage = record.get("usage")
                if not isinstance(usage, dict) or set(usage) != set(refs) or any(not _number(v) or v < 0 for v in (usage or {}).values()):
                    errors.append(f"{path}.usage must specify nonnegative finite usage for every member")
                if not isinstance(record.get("unit"), str) or not record["unit"]:
                    errors.append(f"{path}.unit is required")
    return _result(errors)


def validate_selection(contract, selected_profile_ids):
    """Check a selection against exclusivity and additive shared resources."""
    reasons = []
    if not _strings(selected_profile_ids) or len(selected_profile_ids) != len(set(selected_profile_ids)):
        return {"status": "invalid", "reasons": ["selection must contain unique profile IDs"]}
    selected = set(selected_profile_ids)
    available = {p["id"] for p in contract.get("operating_profiles", [])}
    if selected - available:
        reasons.append("unknown selected profile IDs: " + ", ".join(sorted(selected - available)))
    constraints = contract.get("constraints", {})
    for rule in constraints.get("exclusive_sets", []):
        if len(selected.intersection(rule["profile_ids"])) > rule["max_selected"]:
            reasons.append(f"exclusive set {rule['id']} exceeded")
    for rule in constraints.get("shared_resources", []):
        usage = sum(rule["usage"][pid] for pid in selected.intersection(rule["profile_ids"]))
        if usage > rule["capacity"]:
            reasons.append(f"shared resource {rule['id']} exceeded ({usage} > {rule['capacity']} {rule['unit']})")
    return {"status": "invalid" if reasons else "valid", "reasons": reasons}


def _metric_match(offer, request):
    if offer is None:
        return "unknown", "required metric is missing"
    odim, ofactor = UNITS.get(offer["unit"], (offer["unit"], 1))
    rdim, rfactor = UNITS.get(request["unit"], (request["unit"], 1))
    if odim != rdim:
        return "incompatible", "metric units are incompatible"
    if offer["mode"] == "unknown" or request["mode"] == "unknown":
        return "unknown", "metric mode is unknown"
    lower = request["minimum"]
    upper = request["maximum"]
    if lower is None and upper is None:
        return "unknown", "requested metric bounds are unknown"
    omin, omax = offer["minimum"], offer["maximum"]
    if (lower is not None and omin is None) or (upper is not None and omax is None):
        return "unknown", "required offered bound is unknown"
    rlo = -math.inf if lower is None else lower * rfactor
    rhi = math.inf if upper is None else upper * rfactor
    olo = -math.inf if omin is None else omin * ofactor
    ohi = math.inf if omax is None else omax * ofactor
    if olo >= rlo and ohi <= rhi:
        return "satisfied", "offered interval meets requested interval"
    if offer["mode"] == "configurable" and max(olo, rlo) <= min(ohi, rhi):
        return "requires-configuration", "configure offered metric within requested interval"
    return "incompatible", "offered interval cannot guarantee requested bounds"


def _combine(statuses):
    for status in ("incompatible", "unknown", "requires-configuration"):
        if status in statuses:
            return status
    return "satisfied"


def _claim_match(offer, request, profile_evidence):
    statuses, reasons = [], []
    for name, expected in request["attributes"].items():
        actual = offer["attributes"].get(name)
        if actual is None:
            statuses.append("unknown")
            reasons.append(f"attribute {name} is missing")
        elif isinstance(expected, list):
            if not isinstance(actual, list) or not set(expected).issubset(actual):
                statuses.append("incompatible")
                reasons.append(f"attribute {name} does not include requested values")
        elif actual != expected:
            statuses.append("incompatible")
            reasons.append(f"attribute {name} differs")
    metrics = {m["name"]: m for m in offer["metrics"]}
    for metric in request["metrics"]:
        status, reason = _metric_match(metrics.get(metric["name"]), metric)
        statuses.append(status)
        reasons.append(metric["name"] + ": " + reason)
        offered = metrics.get(metric["name"])
        missing_request_evidence = request["evidence_status"] == "source-reviewed" and not metric["source_ids"]
        missing_offer_evidence = offered and offer["evidence_status"] == "source-reviewed" and not offered["source_ids"]
        if missing_request_evidence or missing_offer_evidence:
            statuses.append("unknown")
            reasons.append("metric source evidence is missing")
        if metric["conditions"] or offered and offered["conditions"]:
            statuses.append("unknown")
            reasons.append("metric conditions require external evaluation")
    evidence = [offer["evidence_status"], request["evidence_status"], *profile_evidence]
    if any(e in {"unknown", "candidate"} for e in evidence):
        statuses.append("unknown")
        reasons.append("evidence is unknown or pending source review")
    if offer["parameters"] or request["parameters"]:
        statuses.append("unknown")
        reasons.append("legacy parameters require external electrical/semantic evaluation")
    if offer["conditions"] or request["conditions"]:
        statuses.append("unknown")
        reasons.append("claim conditions require external evaluation")
    return {"status": _combine(statuses), "reasons": reasons, "offer_id": offer["id"]}


def match_profiles(provider_contract, provider_profile_id, consumer_contract, consumer_profile_id, registry):
    """Match provider offers to consumer requests in exactly the selected profiles.

    Illustrative evidence qualifies only inside an explicitly illustrative model.
    Results include evidence_status and never certify hardware compatibility.
    """
    errors = []
    for name, contract in (("provider", provider_contract), ("consumer", consumer_contract)):
        errors.extend(name + ": " + e for e in validate_contract(contract, registry)["errors"])
    if errors:
        return {"status": "unknown", "reasons": errors, "matches": [], "evidence_status": "unknown"}
    provider = next((p for p in provider_contract["operating_profiles"] if p["id"] == provider_profile_id), None)
    consumer = next((p for p in consumer_contract["operating_profiles"] if p["id"] == consumer_profile_id), None)
    if provider is None or consumer is None:
        return {"status": "unknown", "reasons": ["unknown profile ID"], "matches": [], "evidence_status": "unknown"}
    for contract, pid in ((provider_contract, provider_profile_id), (consumer_contract, consumer_profile_id)):
        selection = validate_selection(contract, [pid])
        if selection["status"] != "valid":
            return {"status": "incompatible", "reasons": selection["reasons"], "matches": [], "evidence_status": "unknown"}
    offers = [c for c in provider_contract["offers"] if c["id"] in provider["offer_ids"]]
    requests = [c for c in consumer_contract["requests"] if c["id"] in consumer["request_ids"]]
    matches = []
    evidence = [provider["evidence_status"], consumer["evidence_status"]]
    for request in requests:
        candidates = [_claim_match(offer, request, evidence) for offer in offers if offer["capability"] == request["capability"]]
        if candidates:
            rank = {s: i for i, s in enumerate(("satisfied", "requires-configuration", "unknown", "incompatible"))}
            result = min(candidates, key=lambda item: rank[item["status"]])
        else:
            result = {"status": "unknown", "reasons": ["no offered claim for required capability"]}
        result["request_id"] = request["id"]
        matches.append(result)
    allocated = [m["offer_id"] for m in matches if "offer_id" in m]
    repeated = {offer_id for offer_id in allocated if allocated.count(offer_id) > 1}
    for result in matches:
        if result.get("offer_id") in repeated:
            result["status"] = _combine([result["status"], "unknown"])
            result["reasons"].append("repeated offer use requires explicit joint allocation evaluation")
    statuses = [m["status"] for m in matches]
    reasons = []
    if not requests:
        statuses.append("unknown")
        reasons.append("selected consumer profile has no requests")
    if provider["conditions"] or consumer["conditions"]:
        statuses.append("unknown")
        reasons.append("profile conditions require external evaluation")
    selected_offers = [offer for offer in offers if offer["id"] in allocated]
    statuses_evidence = evidence + [c["evidence_status"] for c in selected_offers + requests]
    evidence_status = "illustrative" if "illustrative" in statuses_evidence else "source-reviewed"
    if any(e in {"unknown", "candidate"} for e in statuses_evidence):
        evidence_status = "unknown"
    return {"status": _combine(statuses), "reasons": reasons, "matches": matches, "evidence_status": evidence_status}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--registry", default=str(Path(__file__).resolve().parents[1] / "data/capabilities.json"))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("registry")
    validate = sub.add_parser("validate")
    validate.add_argument("contract")
    selection = sub.add_parser("selection")
    selection.add_argument("contract")
    selection.add_argument("profiles", nargs="*")
    match = sub.add_parser("match")
    match.add_argument("provider")
    match.add_argument("provider_profile")
    match.add_argument("consumer")
    match.add_argument("consumer_profile")
    args = parser.parse_args(argv)
    read = lambda path: json.loads(Path(path).read_text(encoding="utf-8-sig"))
    try:
        registry = load_registry(args.registry)
        if args.command == "registry":
            result = validate_registry(registry)
        elif args.command == "validate":
            result = validate_contract(read(args.contract), registry)
        elif args.command == "selection":
            contract = read(args.contract)
            result = validate_contract(contract, registry)
            if result["valid"]:
                result = validate_selection(contract, args.profiles)
        else:
            result = match_profiles(read(args.provider), args.provider_profile, read(args.consumer), args.consumer_profile, registry)
    except (ValueError, OSError) as exc:
        result = {"valid": False, "errors": [str(exc)]}
    print(json.dumps(result, indent=2, allow_nan=False))
    return 1 if result.get("valid") is False or result.get("status") in {"invalid", "incompatible", "unknown"} else 0


if __name__ == "__main__":
    raise SystemExit(main())
