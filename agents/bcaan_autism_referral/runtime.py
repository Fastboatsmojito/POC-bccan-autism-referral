"""Production runtime for the BCAAN Autism Referral agent.

Two execution paths behind one `handle_message()` entry point:

1. **MAF / Foundry path** (when configured): a Microsoft Agent Framework `ChatAgent` running on
   Azure AI Foundry Agent Service, with the shared MCP skills bound as tools. Managed identity
   only. Guardrails/evals/tracing come from the Foundry project the agent is deployed into.

2. **Deterministic fallback** (default / offline demo): the `ReferralCoordinator` pipeline in
   `agent.py` driven by named synthetic scenarios. Keeps the catalog demoable with zero Azure
   setup and is what the eval suite exercises.

The Teams adapter (delivery/teams) calls `handle_message()` and never needs to know which path
is active.
"""

from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

import yaml

from skills.common.config import settings

from .agent import ReferralCoordinator, _load_scenario

_HERE = Path(__file__).parent

# Each shared skill is launched as an MCP stdio server and bound as a tool.
_SKILL_MODULES: dict[str, str] = {
    "fhir-access": "skills.fhir_access.server",
    "terminology": "skills.terminology.server",
    "grounding": "skills.grounding.server",
    "deid-consent": "skills.deid_consent.server",
    "approval-hitl": "skills.approval_hitl.server",
    "provider-directory": "skills.provider_directory.server",
}

# Capture MAF import availability without breaking the package when it is not installed.
try:  # pragma: no cover - depends on optional Azure/MAF install
    from agent_framework import ChatAgent, MCPStdioTool  # type: ignore
    from agent_framework.azure import AzureAIAgentClient  # type: ignore
    from azure.identity.aio import DefaultAzureCredential  # type: ignore

    _MAF_IMPORT_ERROR: Exception | None = None
except Exception as exc:  # noqa: BLE001 - optional dependency
    ChatAgent = MCPStdioTool = AzureAIAgentClient = DefaultAzureCredential = None  # type: ignore
    _MAF_IMPORT_ERROR = exc


def runtime_available() -> bool:
    """True when the MAF/Foundry path can run (deps installed + Foundry endpoint configured)."""
    return (
        _MAF_IMPORT_ERROR is None
        and not settings.is_simulation
        and bool(settings.foundry_project_endpoint)
    )


def build_instructions() -> str:
    """Agent instructions grounded in the manifest + grounding brief, enforcing guardrails."""
    manifest = yaml.safe_load((_HERE / "manifest.yaml").read_text(encoding="utf-8"))
    grounding = (_HERE / "grounding.md").read_text(encoding="utf-8")
    return f"""You are the {manifest['display_name']}.

Purpose: {manifest['description']}

You coordinate BC pediatric autism / neurodevelopmental referrals. You MUST:
- Use the provider-directory tool to route to BCAAN vs CDBC and the correct health-authority form.
- Use the grounding tool and CITE the source document for every recommendation.
- Use the terminology tool to code the referral reason (ICD-10-CA / SNOMED CT-CA).
- Use fhir-access to structure the referral as a CA:eReC FHIR ServiceRequest.
- Use deid-consent before handling any free-text note (fail closed if consent is absent).
- ALWAYS call approval-hitl (request_approval) before anything is finalized or transmitted.

You MUST NOT: diagnose autism, make funding/benefit eligibility decisions, or auto-submit a
referral without human approval. All patient data is synthetic. Keep data in Canada regions.

Grounding brief (authoritative sources):
{grounding}
"""


async def _run_with_maf(user_message: str) -> str:  # pragma: no cover - requires Azure/MAF
    """Run one turn on Foundry Agent Service with MCP skills bound as tools."""
    import contextlib

    tools = [
        MCPStdioTool(name=name, command="python", args=["-m", module])
        for name, module in _SKILL_MODULES.items()
    ]

    async with contextlib.AsyncExitStack() as stack:
        cred = await stack.enter_async_context(
            DefaultAzureCredential(exclude_interactive_browser_credential=True)
        )
        client = await stack.enter_async_context(
            AzureAIAgentClient(
                async_credential=cred,
                project_endpoint=settings.foundry_project_endpoint,
                model_deployment_name=settings.foundry_model_deployment,
            )
        )
        for tool in tools:
            await stack.enter_async_context(tool)

        agent = ChatAgent(
            chat_client=client,
            name="bcaan-autism-referral",
            instructions=build_instructions(),
            tools=tools,
        )
        result = await agent.run(user_message)
        return getattr(result, "text", str(result))


def _run_scenario(name: str) -> str:
    """Deterministic path: run a named synthetic scenario and format a summary."""
    scenario = _load_scenario(name)
    result = ReferralCoordinator().run(scenario)
    return format_summary(name, result.as_dict())


def format_summary(scenario_name: str, result: dict[str, Any]) -> str:
    """Human-readable markdown summary for a delivery surface (Teams, CLI, etc.)."""
    gaps = result.get("completeness_gaps") or []
    econsult = result.get("econsult_recommendation") or {}
    dest = result.get("destination") or {}
    coded = result.get("coded_reason") or {}
    lines = [
        f"**BCAAN Referral Coordinator** — scenario `{scenario_name}`",
        "",
        f"- **Eligible:** {result.get('eligible')}",
        f"- **Program:** {result.get('program')} — _{result.get('routing_rationale')}_",
        f"- **Destination:** {dest.get('name', 'n/a')} (form: `{dest.get('form_id', 'n/a')}`)",
        f"- **Coded reason:** {coded.get('display', 'n/a')} (`{coded.get('code', '-')}`)",
    ]
    if gaps:
        lines.append(f"- **Completeness gaps ({len(gaps)}):**")
        lines += [f"    - {g['label']}" for g in gaps]
    else:
        lines.append("- **Completeness gaps:** none")
    if econsult.get("recommended"):
        lines.append(f"- **eConsult recommended:** {econsult.get('reason')}")
    else:
        lines.append("- **eConsult:** not needed — proceed with eReferral")
    approval = result.get("approval") or {}
    lines.append(f"- **Approval:** {approval.get('status', 'n/a')} (human sign-off required)")
    srcs = {c["source"] for c in (result.get("citations") or [])}
    if srcs:
        lines.append(f"- **Grounded in:** {', '.join(sorted(srcs))}")
    return "\n".join(lines)


async def ahandle_message(text: str) -> str:
    """Async entry point used by delivery adapters that run inside an event loop (Teams).

    Commands:
      - "scenario <name>"  -> run a named synthetic scenario (works offline)
      - "scenarios"        -> list available scenarios
      - anything else      -> MAF/Foundry agent if configured, else help
    """
    text = (text or "").strip()
    lowered = text.lower()

    if lowered in {"scenarios", "list", "help", ""}:
        available = sorted(p.stem for p in (_HERE / "data" / "referrals").glob("*.json"))
        return (
            "Send `scenario <name>` to run a synthetic referral. Available:\n"
            + "\n".join(f"- `{s}`" for s in available)
        )

    if lowered.startswith("scenario "):
        name = text.split(" ", 1)[1].strip()
        try:
            return _run_scenario(name)
        except SystemExit as exc:
            return str(exc)

    if runtime_available():
        return await _run_with_maf(text)

    return (
        "MAF/Foundry runtime is not configured (set HCAI_RUN_MODE=azure and "
        "FOUNDRY_PROJECT_ENDPOINT). For offline demos send `scenario <name>` — try `scenarios`."
    )


def handle_message(text: str) -> str:
    """Sync entry point (CLI / agent.py). Safe to call when no event loop is running."""
    return asyncio.run(ahandle_message(text))


def _cli() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="BCAAN agent runtime (MAF/Foundry or offline).")
    parser.add_argument("message", nargs="*", help="message or 'scenario <name>'")
    args = parser.parse_args()
    message = " ".join(args.message) or "scenarios"
    print(handle_message(message))


if __name__ == "__main__":
    _cli()
