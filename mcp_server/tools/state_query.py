from __future__ import annotations

from mcp_server.state import _state


def get_state() -> dict:
    """Return the current simulation state. Read-only — does not modify any server-side state."""
    return {
        "ok": True,
        "state": {
            "step": _state.step,
            "value": _state.value,
            "history": list(_state.history),
        },
    }
