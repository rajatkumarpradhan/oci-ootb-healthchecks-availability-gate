# TEMPLATE ONLY - not validated with terraform plan/apply.
# The OOTB wiring this repo gates: OCI Health Checks (vantage-point monitors)
#   -> OCI Monitoring (health-check metrics)
#   -> OCI Monitoring alarm -> Notifications topic.

variable "compartment_ocid" { type = string }

resource "oci_health_checks_http_monitor" "storefront" {
  compartment_id      = var.compartment_ocid
  display_name        = "storefront-https"
  protocol            = "HTTPS"
  targets             = ["www.example.com"]
  vantage_point_names = ["bom", "hyd", "del"]
  is_enabled          = true
  interval_in_seconds = 60
  timeout_in_seconds  = 10
}

resource "oci_monitoring_alarm" "storefront_health" {
  compartment_id        = var.compartment_ocid
  display_name          = "storefront-health-breach"
  metric_compartment_id = var.compartment_ocid
  namespace             = "oci_healthchecks"
  query                 = "HTTP[1m]{monitorId = \"${oci_health_checks_http_monitor.storefront.id}\"}.groupingFunction().mean() < 99.9"
  severity              = "CRITICAL"
  destinations          = ["REPLACE_WITH_ONS_TOPIC_OCID"]
  is_enabled            = true
}
