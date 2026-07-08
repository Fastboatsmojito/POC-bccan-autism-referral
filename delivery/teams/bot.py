"""Microsoft Teams adapter for the agent catalog.

Thin L7 surface: receives Teams messages and routes them to the SELECTED agent's runtime
(`agents.<AGENT>.runtime.ahandle_message`). No agent logic lives here. The same bot serves
any agent — choose one with the AGENT env var (default: bcaan_autism_referral).

Auth: Bot Framework authentication (managed identity / Entra app). No secrets in code.

Run locally (Bot Framework Emulator points at http://localhost:3978/api/messages):
    python -m delivery.teams.bot
"""

from __future__ import annotations

import importlib
import os
import sys
from typing import Awaitable, Callable

AGENT = os.getenv("AGENT", "bcaan_autism_referral")


def _load_agent_handler() -> Callable[[str], Awaitable[str]]:
    """Import the selected agent's async message handler."""
    module = importlib.import_module(f"agents.{AGENT}.runtime")
    return module.ahandle_message


def build_app():
    """Build the aiohttp app hosting the Teams bot. Imports Bot Framework lazily."""
    try:
        from aiohttp import web
        from botbuilder.core import ActivityHandler, MessageFactory, TurnContext
        from botbuilder.core.integration import aiohttp_error_middleware
        from botbuilder.integration.aiohttp import (
            CloudAdapter,
            ConfigurationBotFrameworkAuthentication,
        )
        from botbuilder.schema import Activity
    except Exception as exc:  # noqa: BLE001
        raise SystemExit(
            "Teams adapter needs the 'teams' extras. Install with:\n"
            '    pip install -e ".[teams]"\n'
            f"(import error: {exc})"
        )

    class _BotConfig:
        """Bot Framework auth config from environment (managed identity friendly)."""

        APP_ID = os.getenv("MicrosoftAppId", "")
        APP_PASSWORD = os.getenv("MicrosoftAppPassword", "")
        APP_TYPE = os.getenv("MicrosoftAppType", "MultiTenant")
        APP_TENANTID = os.getenv("MicrosoftAppTenantId", "")

    handler = _load_agent_handler()

    class CatalogBot(ActivityHandler):
        async def on_message_activity(self, turn_context: TurnContext):
            user_text = (turn_context.activity.text or "").strip()
            try:
                reply = await handler(user_text)
            except Exception as exc:  # noqa: BLE001 - surface errors to the user, keep bot alive
                reply = f"Sorry, something went wrong handling that: {exc}"
            await turn_context.send_activity(MessageFactory.text(reply))

        async def on_members_added_activity(self, members_added, turn_context: TurnContext):
            for member in members_added:
                if member.id != turn_context.activity.recipient.id:
                    await turn_context.send_activity(
                        MessageFactory.text(
                            f"BCAAN Referral Coordinator ({AGENT}) is ready. "
                            "Send `scenarios` to see demo referrals, or `scenario happy_path`."
                        )
                    )

    adapter = CloudAdapter(ConfigurationBotFrameworkAuthentication(_BotConfig()))
    bot = CatalogBot()

    async def messages(req: "web.Request") -> "web.Response":
        return await adapter.process(req, bot)

    async def health(_req: "web.Request") -> "web.Response":
        return web.json_response({"status": "ok", "agent": AGENT})

    app = web.Application(middlewares=[aiohttp_error_middleware])
    app.router.add_post("/api/messages", messages)
    app.router.add_get("/healthz", health)
    return app


def main() -> None:
    from aiohttp import web

    port = int(os.getenv("PORT", "3978"))
    try:
        app = build_app()
    except SystemExit as exc:
        print(exc)
        sys.exit(1)
    print(f"Teams adapter for agent '{AGENT}' listening on http://localhost:{port}/api/messages")
    web.run_app(app, host="0.0.0.0", port=port)


if __name__ == "__main__":
    main()
