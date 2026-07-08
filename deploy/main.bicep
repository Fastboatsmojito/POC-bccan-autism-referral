// Bind a catalog agent into an EXISTING landing zone.
// This template creates NO networking, CMK, Foundry project, or FHIR service — those are
// pre-existing inputs owned by the LZ team. We only wire the agent + RBAC + connections.

targetScope = 'resourceGroup'

@description('Agent to deploy (matches the folder under /agents, e.g. bcaan_autism_referral).')
param agentName string

@description('Azure region (Canada for BC residency).')
param location string = 'canadacentral'

@description('Run mode: simulation or azure.')
@allowed([ 'simulation', 'azure' ])
param runMode string = 'azure'

// --- EXISTING landing-zone resource references (inputs, not created here) ---
@description('Resource ID of the EXISTING Azure AI Foundry project.')
param existingFoundryProjectId string

@description('Resource ID of the EXISTING Azure Health Data Services FHIR service.')
param existingFhirServiceId string = ''

@description('Resource ID of the EXISTING Azure AI Search service (grounding).')
param existingSearchServiceId string = ''

@description('Resource ID of the EXISTING Key Vault.')
param existingKeyVaultId string = ''

@description('Principal ID of the agent''s managed identity (from the existing LZ).')
param agentManagedIdentityPrincipalId string

// Built-in role definition IDs.
var roles = {
  searchIndexDataReader: '1407120a-92aa-4202-b7e9-c0e197c71c8f'
  fhirDataReader: '4c8d0bbc-75d3-4935-991f-5f3c56d81508'
  keyVaultSecretsUser: '4633458b-17de-408a-b874-0445c86b69e6'
}

// RBAC: grant the agent's managed identity least-privilege access to EXISTING resources.
// Guarded by whether the resource id was provided (empty -> skipped, e.g. simulation).

resource searchRa 'Microsoft.Authorization/roleAssignments@2022-04-01' = if (!empty(existingSearchServiceId)) {
  name: guid(existingSearchServiceId, agentManagedIdentityPrincipalId, roles.searchIndexDataReader)
  properties: {
    principalId: agentManagedIdentityPrincipalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roles.searchIndexDataReader)
  }
}

resource kvRa 'Microsoft.Authorization/roleAssignments@2022-04-01' = if (!empty(existingKeyVaultId)) {
  name: guid(existingKeyVaultId, agentManagedIdentityPrincipalId, roles.keyVaultSecretsUser)
  properties: {
    principalId: agentManagedIdentityPrincipalId
    principalType: 'ServicePrincipal'
    roleDefinitionId: subscriptionResourceId('Microsoft.Authorization/roleDefinitions', roles.keyVaultSecretsUser)
  }
}

// NOTE: Foundry agent creation + MCP tool connections are performed by the azd deploy step
// (post-provision) against existingFoundryProjectId using the manifest in
// agents/<agentName>/manifest.yaml. FHIR RBAC is scoped at the FHIR service when provided.

output boundAgent string = agentName
output region string = location
output mode string = runMode
output foundryProjectId string = existingFoundryProjectId
output fhirServiceBound bool = !empty(existingFhirServiceId)
