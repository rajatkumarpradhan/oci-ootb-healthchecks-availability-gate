"""Availability gate rules over synthetic OCI Health Checks exports."""

from .model import availability

RANK = {"CRITICAL": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}


class Finding:
    def __init__(self, rule, severity, message):
        self.rule = rule
        self.severity = severity
        self.message = message

    def line(self):
        return "[%-8s] %s %s" % (self.severity, self.rule, self.message)


def check(env):
    findings = []
    monitors = env["monitors"]
    results = env["results"]

    for mon in monitors:
        name = mon["name"]
        if not mon["enabled"]:
            if mon["required"]:
                findings.append(Finding("HAG004", "MEDIUM",
                    "required monitor %r is disabled; the endpoint has no "
                    "health coverage" % name))
            continue

        if len(mon["vantage_points"]) < 3:
            findings.append(Finding("HAG003", "MEDIUM",
                "monitor %r uses only %d vantage point(s); OCI recommends 3+ "
                "for reliable health signal" % (name, len(mon["vantage_points"]))))

        avail = availability(results, mon["id"])
        if avail is not None and avail < mon["slo"]:
            findings.append(Finding("HAG001", "CRITICAL",
                "monitor %r availability %.2f%% is below its %.2f%% SLO"
                % (name, avail, mon["slo"])))

        rows = [r for r in results if r["monitor_id"] == mon["id"]]
        dead = [r["vantage_point"] for r in rows if r["failed"] == r["total"]]
        if len(dead) == 1:
            findings.append(Finding("HAG002", "HIGH",
                "monitor %r is 100%% failing from vantage point %s; likely a "
                "regional path problem, not a global outage" % (name, dead[0])))

        if not mon.get("alarm"):
            findings.append(Finding("HAG005", "LOW",
                "monitor %r has no Monitoring alarm on its health metrics; "
                "failures would not page anyone" % name))

    return findings


def sort_key(f):
    return (RANK[f.severity], f.rule, f.message)


def run_all(env):
    findings = check(env)
    findings.sort(key=sort_key)
    return findings
