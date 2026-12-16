// Deploys the rule library: each file in rules/ becomes one Sentinel analytics rule. The kit's own checks read
// the same files, so what is deployed and what is compared can't differ. Not compiled or deployed by this kit's
// tests: run it with -WhatIf in a test workspace first (workbook Chapter 05).
//
// A rule removed from this list stays in the workspace. Delete it there too, under the same change record.
param workspaceName string

// loadJsonContent needs each path written out, so add a line here for each new rule file.
var library = [
  loadJsonContent('../rules/FMP-DET-01.json')
  loadJsonContent('../rules/FMP-DET-11.json')
  loadJsonContent('../rules/FMP-DET-15.json')
  loadJsonContent('../rules/FMP-DET-19.json')
  loadJsonContent('../rules/FMP-DET-21.json')
  loadJsonContent('../rules/FMP-DET-22.json')
  loadJsonContent('../rules/FMP-DET-23.json')
  loadJsonContent('../rules/FMP-DET-38.json')
]

resource workspace 'Microsoft.OperationalInsights/workspaces@2023-09-01' existing = {
  name: workspaceName
}

resource rules 'Microsoft.SecurityInsights/alertRules@2025-09-01' = [for rule in library: {
  scope: workspace
  name: rule.name
  kind: 'Scheduled'
  properties: rule.properties
}]
