# oci-ootb-healthchecks-availability-gate

**Category: OOTB project - wires built-in (native) OCI services, with a
custom gate around them.** The health-monitoring pipeline itself is 100%
native OCI:

1. **OCI Health Checks** - HTTP/ping monitors probe endpoints from multiple
   vantage points (Mumbai, Hyderabad, Delhi...).
2. **OCI Monitoring** - health-check result metrics (availability %, error
   counts) land automatically.
3. **OCI Monitoring alarm + Notifications** - an alarm on the health metric
   pages someone when availability breaches.

## What is custom code vs native configuration

- Native configuration: everything above. `terraform/main.tf` shows the
  wiring as a TEMPLATE ONLY - it has NOT been validated with
  `terraform plan`/`apply` and was never run against a tenancy.
- Custom code (`hag_gate/`, Python stdlib only): a gate that reads an export
  describing the monitors and their recent vantage-point results, computes
  availability, and fails CI when the setup or the signal is wrong. This is
  the part that ran - locally and in GitHub Actions.

## Gate rules

| Rule | Severity | Fires when |
| --- | --- | --- |
| HAG001 | CRITICAL | a monitor's measured availability is below its SLO |
| HAG002 | HIGH | exactly one vantage point is 100% failing (regional path problem, not global outage) |
| HAG003 | MEDIUM | a monitor uses fewer than 3 vantage points |
| HAG004 | MEDIUM | a required monitor is disabled |
| HAG005 | LOW | a monitor has no alarm on its health metrics |

Exit codes: `0` clean, `2` findings, `3` usage/input error.

## What actually ran vs what did not

- Ran: the gate (`python -m hag_gate ...`) on synthetic environment exports,
  19 unit tests, and CI on Python 3.10/3.11/3.12 with demo steps that must
  exit 2 (messy) and 0 (clean).
- Did NOT run: anything against a live OCI tenancy. The `examples/` JSON is
  synthetic data in the shape of Health Checks monitor listings and result
  aggregates. The Terraform file is a wiring sketch for a future live
  setup, not an applied configuration.

## Run it

```
python -m hag_gate run-all examples/env_messy.json   # 6 findings, exit 2
python -m hag_gate run-all examples/env_clean.json   # clean, exit 0
```

## Test it

```
python -m unittest discover -s tests -v
```
