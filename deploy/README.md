# Deploy — bind agents into an EXISTING landing zone

**This folder never creates a landing zone.** A separate team owns the LZ (VNet, Private Link,
CMK, Entra, region) in the target tenant. Here we only **bind** an agent to those pre-existing
resources: provision the Foundry agent + tool connections and assign managed-identity RBAC.

## Per-agent, selectable deployment
Choose which agent to deploy via the `AGENT` variable. The catalog is never deployed as one unit.

```bash
# demo (Microsoft tenant, synthetic data)
azd env new bcaan-demo
azd env set AGENT bcaan_autism_referral
azd env set HCAI_RUN_MODE simulation
azd up

# poc (customer tenant, binds to their existing LZ resources)
azd env new bcaan-poc
azd env set AGENT bcaan_autism_referral
azd env set HCAI_RUN_MODE azure
# fill bindings (existing resource ids) in bindings.bicepparam, then:
azd up
```

## What `main.bicep` does (and does NOT)
- **Does:** create the Foundry agent/deployment + MCP tool connections; assign RBAC on
  existing resources (FHIR, AI Search, Key Vault) to the agent's managed identity.
- **Does NOT:** create networking, CMK, Foundry project, FHIR service, or the LZ. Those are
  inputs (`existing*` resource ids in `bindings.bicepparam`).

## Region / residency
Commercial Azure only (v1). For BC, pin to Canada regions (`canadacentral` / `canadaeast`).
Set in `bindings.bicepparam` and `.env` (`AZURE_REGION`).

## Auth
Managed identity only — no keys/secrets. `DefaultAzureCredential` at runtime.
