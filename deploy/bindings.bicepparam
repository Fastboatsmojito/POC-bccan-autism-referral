using './main.bicep'

// Which agent to deploy (folder name under /agents).
param agentName = 'bcaan_autism_referral'

// BC data residency (Canada regions only, commercial Azure).
param location = 'canadacentral'
param runMode = 'azure'

// ---- Fill these with EXISTING landing-zone resource IDs (owned by the LZ team) ----
// Leave blank to skip the corresponding RBAC binding (e.g. for a simulation deploy).
param existingFoundryProjectId = '' // e.g. /subscriptions/<sub>/resourceGroups/<rg>/providers/Microsoft.CognitiveServices/accounts/<foundry>/projects/<proj>
param existingFhirServiceId = ''
param existingSearchServiceId = ''
param existingKeyVaultId = ''

// Principal ID of the agent's managed identity provisioned in the existing LZ.
param agentManagedIdentityPrincipalId = ''
