"""Client-scoped permission check. Every data tool calls `authorize` before touching data.

The session's client comes from the server-side session record, never from the model or the prompt.
"""

from __future__ import annotations

import json
import logging
import threading
from datetime import datetime, timezone
from pathlib import Path

log = logging.getLogger("guard")
_audit_lock = threading.Lock()


class PermissionDenied(Exception):
    """The requested client is not the client this session is bound to."""

    def __init__(self, requested: str, tool: str) -> None:
        self.requested = requested
        self.tool = tool
        super().__init__(
            f"PERMISSION_DENIED: this session is bound to one client; {tool} refused data for "
            f"client {requested!r}."
        )


def audit(path: Path | None, record: dict) -> None:
    record = {"ts": datetime.now(timezone.utc).isoformat(timespec="seconds"), **record}
    log.warning("audit %s", record)
    if path is None:
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with _audit_lock, path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")


def authorize(
    session_client_id: str,
    requested_client_id: object,
    *,
    tool: str,
    session_id: str = "",
    audit_path: Path | None = None,
) -> None:
    """Raise PermissionDenied unless the requested client is exactly the session's client."""
    if not isinstance(requested_client_id, str) or requested_client_id != session_client_id:
        audit(
            audit_path,
            {
                "event": "permission_denied",
                "session_id": session_id,
                "session_client": session_client_id,
                "requested_client": str(requested_client_id)[:80],
                "tool": tool,
            },
        )
        raise PermissionDenied(str(requested_client_id)[:80], tool)
