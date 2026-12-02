"""Validate versioned illustrative profiles without selecting or calling models."""
from __future__ import annotations
from collections import Counter
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent
TASKS = {"writing", "summarization", "reasoning", "coding"}
POLICY = "illustrative-selection-v1"


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("Duplicate JSON field: " + key)
        result[key] = value
    return result


def _constant(value):
    raise ValueError("Non-finite JSON number: " + value)


def parse_json(text):
    # Decimal values are parsed directly from JSON, never through binary floats.
    return json.loads(text,
                      parse_float=Decimal, parse_constant=_constant, object_pairs_hook=_pairs)


def read_registry(path):
    return parse_json(Path(path).read_text(encoding="utf-8"))


def _number(value, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        return False
    number = Decimal(str(value))
    return number.is_finite() and (number > 0 if positive else number >= 0)


def _integer(value, low, high=None):
    return type(value) is int and value >= low and (high is None or value <= high)


def _nonempty(value):
    return isinstance(value, str) and bool(value.strip())


def _provenance(value, prefix):
    errors = []
    if not isinstance(value, dict):
        return [prefix + ": required object"]
    if value.get("kind") != "illustrative":
        errors.append(prefix + ".kind: must be illustrative")
    for field in ("source", "note"):
        if not _nonempty(value.get(field)):
            errors.append(prefix + "." + field + ": required nonempty string")
    stamp = value.get("date")
    try:
        if not isinstance(stamp, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", stamp):
            raise ValueError()
        date.fromisoformat(stamp)
    except ValueError:
        errors.append(prefix + ".date: expected a real YYYY-MM-DD date")
    return errors


def validate_registry(registry):
    if not isinstance(registry, dict):
        return dict(valid=False, registry_errors=["registry: expected object"], profiles=[], usable_model_ids=[])
    errors = []
    if type(registry.get("schema_version")) is not int or registry["schema_version"] != 1:
        errors.append("schema_version: expected 1")
    version = registry.get("profile_version")
    if not isinstance(version, str) or not re.fullmatch(r"illustrative-profiles-v[1-9]\d*", version):
        errors.append("profile_version: expected illustrative-profiles-vN")
    if registry.get("policy_version") != POLICY:
        errors.append("policy_version: unsupported policy")
    if registry.get("status") != "fictional-development-fixtures-not-provider-facts":
        errors.append("status: expected explicit fictional fixture status")
    errors.extend(_provenance(registry.get("provenance"), "provenance"))
    models = registry.get("models")
    if not isinstance(models, list) or not models:
        return dict(valid=False, registry_errors=errors + ["models: expected nonempty list"],
                    profiles=[], usable_model_ids=[])
    counts = Counter(m["id"] for m in models if isinstance(m, dict) and isinstance(m.get("id"), str))
    profiles = []
    for index, model in enumerate(models):
        issues = []
        if not isinstance(model, dict):
            profiles.append(dict(index=index, id=None, valid=False, errors=["profile: expected object"]))
            continue
        for field in ("id", "provider"):
            if not _nonempty(model.get(field)):
                issues.append(field + ": required nonempty string")
        identifier = model.get("id")
        if isinstance(identifier, str) and counts[identifier] > 1:
            issues.append("id: duplicate; all occurrences are invalid")
        if model.get("profile_version") != version:
            issues.append("profile_version: must match registry version")
        issues.extend(_provenance(model.get("provenance"), "provenance"))
        tasks = model.get("tasks")
        tasks_valid = isinstance(tasks, list) and bool(tasks) and all(isinstance(t, str) and t in TASKS for t in tasks)
        if not tasks_valid or len(set(tasks)) != len(tasks):
            issues.append("tasks: expected unique supported task names")
        fit = model.get("task_fit")
        if not isinstance(fit, dict):
            issues.append("task_fit: required object")
        else:
            if tasks_valid and set(fit) != set(tasks):
                issues.append("task_fit: keys must exactly match supported tasks")
            for task, score in fit.items():
                if task not in TASKS or not _integer(score, 0, 100):
                    issues.append("task_fit." + str(task) + ": expected supported task with integer 0–100")
        for field in ("input_usd_per_million", "output_usd_per_million"):
            if not _number(model.get(field)):
                issues.append(field + ": expected finite nonnegative numeric rate")
        if not _integer(model.get("context_tokens"), 1):
            issues.append("context_tokens: expected positive integer")
        if not _number(model.get("modeled_latency_seconds"), positive=True):
            issues.append("modeled_latency_seconds: expected finite positive number")
        if model.get("origin") not in (None, "unknown", "us", "china"):
            issues.append("origin: expected null, unknown, us or china")
        profiles.append(dict(index=index, id=identifier, valid=not issues, errors=issues))
    usable = [p["id"] for p in profiles if p["valid"]] if not errors else []
    return dict(valid=not errors and all(p["valid"] for p in profiles),
                registry_errors=errors, profiles=profiles, usable_model_ids=usable)


def verify_release(catalog=False):
    manifest_file = "catalog-manifest.json" if catalog else "manifest.json"
    active_file = "catalog_registry.json" if catalog else "demo_registry.json"
    manifest = json.loads((ROOT / "data/profiles" / manifest_file).read_text(encoding="utf-8"))
    version = manifest["profile_version"]
    if not re.fullmatch(r"illustrative-profiles-v[1-9]\d*", version):
        raise ValueError("Invalid release version.")
    snapshot_path = ROOT / "data/profiles" / (version + ".json")
    active_bytes = (ROOT / "data" / active_file).read_bytes()
    snapshot_bytes = snapshot_path.read_bytes()
    if active_bytes != snapshot_bytes:
        raise ValueError("Active registry differs from the versioned snapshot.")
    if hashlib.sha256(snapshot_bytes).hexdigest() != manifest["sha256"]:
        raise ValueError("Profile checksum mismatch.")
    registry = read_registry(snapshot_path)
    if registry.get("profile_version") != version or registry.get("policy_version") != manifest["policy_version"]:
        raise ValueError("Release metadata mismatch.")
    return registry, manifest


if __name__ == "__main__":
    try:
        registry, manifest = verify_release()
        report = validate_registry(registry)
        print(json.dumps(dict(report, profile_version=manifest["profile_version"], sha256=manifest["sha256"]), indent=2))
        raise SystemExit(0 if report["valid"] else 1)
    except (ValueError, KeyError, OSError) as error:
        raise SystemExit(str(error))
