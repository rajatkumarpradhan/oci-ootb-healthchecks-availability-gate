"""Load and validate a synthetic OCI Health Checks environment export."""
import json
import os

REQUIRED_TOP = ("monitors", "results")
REQUIRED_MONITOR = ("id", "name", "enabled", "required", "slo", "vantage_points")
REQUIRED_RESULT = ("monitor_id", "vantage_point", "total", "failed")


class LoadError(Exception):
    pass


def load(path):
    if not os.path.exists(path):
        raise LoadError("missing file: %s" % path)
    try:
        with open(path, "r", encoding="utf-8") as fh:
            doc = json.load(fh)
    except json.JSONDecodeError as exc:
        raise LoadError("bad JSON in %s: %s" % (path, exc))
    if not isinstance(doc, dict):
        raise LoadError("environment export must be a JSON object")
    for field in REQUIRED_TOP:
        if field not in doc:
            raise LoadError("environment export missing section %r" % field)
    for i, mon in enumerate(doc["monitors"]):
        for field in REQUIRED_MONITOR:
            if field not in mon:
                raise LoadError("monitors[%d] missing field %r" % (i, field))
        if not isinstance(mon["vantage_points"], list):
            raise LoadError("monitors[%d].vantage_points must be a list" % i)
        if not 0 < mon["slo"] <= 100:
            raise LoadError("monitors[%d].slo must be in (0, 100]" % i)
    for i, res in enumerate(doc["results"]):
        for field in REQUIRED_RESULT:
            if field not in res:
                raise LoadError("results[%d] missing field %r" % (i, field))
        if res["total"] <= 0:
            raise LoadError("results[%d].total must be positive" % i)
        if res["failed"] < 0 or res["failed"] > res["total"]:
            raise LoadError("results[%d].failed out of range" % i)
    return doc


def availability(results, monitor_id):
    """Aggregate availability percent across vantage points for a monitor."""
    rows = [r for r in results if r["monitor_id"] == monitor_id]
    total = sum(r["total"] for r in rows)
    failed = sum(r["failed"] for r in rows)
    if total == 0:
        return None
    return (total - failed) * 100.0 / total
