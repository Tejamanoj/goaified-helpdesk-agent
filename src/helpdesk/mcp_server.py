"""MCP server over the helpdesk Postgres database.

Exposes read-only tools so the agent (or any other MCP client) can look at
tickets without holding SQL of its own.

    python -m helpdesk.mcp_server          # stdio, for an MCP client
    python -m helpdesk.mcp_server --http   # streamable HTTP on 127.0.0.1:8000/mcp

Both tools are unimplemented. When you write them: parameterised queries only
(never build SQL from the arguments), and the connection should use a role that
can only SELECT. The seed data contains fake personal data on purpose, so you
can see the guardrail work.
"""

from __future__ import annotations

import sys

from mcp.server.fastmcp import FastMCP

from .config import Settings, load_settings

mcp = FastMCP("helpdesk-db")

_settings: Settings | None = None


def settings() -> Settings:
    """Load settings once, on first use."""
    global _settings
    if _settings is None:
        _settings = load_settings()
    return _settings


def connect():
    """Open a Postgres connection.

    psycopg is imported here so the module can be imported (and the rest of the
    package tested) without a database driver installed.
    """
    import psycopg

    return psycopg.connect(settings().database_url, autocommit=True)


@mcp.tool()
def get_ticket(ticket_id: str) -> dict:
    """Return one ticket by id, or {"found": false} when there is no such ticket.

    TODO(mcp): SELECT the ticket columns from tickets WHERE ticket_id = %s, one
    row, and return it as a dict. Return {"found": false} rather than raising
    when the id does not exist.
    """
    raise NotImplementedError("TODO(mcp): implement get_ticket with a parameterised query.")


@mcp.tool()
def list_tickets(status: str | None = None, limit: int = 10) -> list[dict]:
    """List tickets, newest first, optionally filtered by status.

    TODO(mcp): SELECT the ticket columns, WHERE status = %s when a status is
    given, ORDER BY created_at DESC LIMIT %s. Clamp limit to something sane
    (1 to 50) so a caller cannot ask for the whole table.
    """
    raise NotImplementedError("TODO(mcp): implement list_tickets with a parameterised query.")


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if "--http" in args:
        mcp.settings.host = "127.0.0.1"
        mcp.settings.port = 8000
        mcp.run(transport="streamable-http")
    else:
        mcp.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
