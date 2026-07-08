# Microsoft Teams delivery adapter

Thin L7 surface that routes Teams messages to a selected agent's runtime. No agent logic here.
The same bot serves any catalog agent — pick one with the `AGENT` env var
(default `bcaan_autism_referral`).

## Install
```bash
pip install -e ".[teams]"
```

## Run locally (Bot Framework Emulator)
```bash
python -m delivery.teams.bot
# Emulator -> http://localhost:3978/api/messages
```
Offline (no Azure), try in the emulator:
- `scenarios`
- `scenario happy_path`
- `scenario missing_community_letter`

With the MAF/Foundry runtime configured (`HCAI_RUN_MODE=azure`, `FOUNDRY_PROJECT_ENDPOINT`),
free-text messages are handled by the deployed agent + MCP tools.

## Auth (no secrets in code)
Bot Framework authentication reads from environment:
`MicrosoftAppId`, `MicrosoftAppType` (MultiTenant/SingleTenant/UserAssignedMSI),
`MicrosoftAppTenantId`, and (only for local password auth) `MicrosoftAppPassword`.
In Azure, prefer **UserAssignedMSI** (managed identity) — no password.

## Publish to Teams
Two options:
1. **Azure Bot + this manifest** — provision an Azure Bot bound to the app id, host this
   aiohttp app (Container Apps/App Service in the existing LZ), package `manifest.json` +
   `color.png`/`outline.png` and upload to Teams.
2. **Foundry one-click** — publish the deployed Foundry agent to Teams/M365 Copilot directly
   (tenant-wide governance). Use this adapter when you need custom channel behavior.

> `manifest.json` uses `${{...}}` placeholders (TEAMS_APP_ID, BOT_ID, BOT_DOMAIN) filled at
> packaging time. Add 192x192 `color.png` and 32x32 `outline.png` icons before upload.
