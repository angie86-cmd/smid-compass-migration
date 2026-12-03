# PRV-003.4: Compass technical logs are kept 30 days, analytic and total.
#
# The workspace default (retention_in_days on the workspace) does not reach the
# tables that Application Insights writes to: in DEV they kept 90 days until set
# per table (2026-12-03, by Azure CLI/PowerShell outside Terraform). These
# resources record that configuration so it is reproducible and drift is visible.
# The tables already exist. They are NOT imported: azurerm 4.81's import leaves
# workspace_id empty and the next Read fails ("cannot parse an empty string"),
# while Create is a plain PUT of the same values, so the first apply only brings
# the tables under state. Destroying one resets it to the workspace default.
# Retention applies only to these Compass tables, not to every App* table.

locals {
  compass_log_retention_days = 30

  compass_log_tables = [
    "AppAvailabilityResults",
    "AppBrowserTimings",
    "AppDependencies",
    "AppEvents",
    "AppExceptions",
    "AppMetrics",
    "AppPageViews",
    "AppPerformanceCounters",
    "AppRequests",
    "AppSystemEvents",
    "AppTraces",
    "AppGenAIContent",
  ]
}

resource "azurerm_log_analytics_workspace_table" "compass" {
  for_each = toset(local.compass_log_tables)

  name                    = each.key
  workspace_id            = azurerm_log_analytics_workspace.smid_compass_dev.id
  retention_in_days       = local.compass_log_retention_days
  total_retention_in_days = local.compass_log_retention_days
}
