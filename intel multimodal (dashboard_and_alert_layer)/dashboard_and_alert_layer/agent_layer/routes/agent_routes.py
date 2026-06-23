"""
Flask blueprint for AI Agent Layer REST endpoints.

Registered at ``/api/`` by :func:`dashboard.backend.app.create_app`.

Endpoints
---------
GET /api/agent_advice     — current advice + trend summary
GET /api/agent_history    — recent advice history  (?n=<int>)
GET /api/agent_rules      — active decision rules metadata
GET /api/agent_status     — lightweight agent status

╔═══════════════════════════════════════════════════════════════════════════╗
║ DEPRECATED — Replaced by ../../../main.py REST API (FastAPI service).    ║
║ See ../../../README.md for migration guide.  Kept for backward compat.   ║
╚═══════════════════════════════════════════════════════════════════════════╝
"""

from flask import Blueprint, jsonify, request

agent_bp = Blueprint("agent", __name__)

# Module-level reference set by set_agent_instance() during startup
_agent_instance = None


def set_agent_instance(agent):
    """Store the HealthAgent singleton for route handlers."""
    global _agent_instance
    _agent_instance = agent


def _get_agent():
    """Return the current agent instance or ``None``."""
    return _agent_instance


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@agent_bp.route("/api/agent_advice", methods=["GET"])
def get_agent_advice():
    """
    Return the latest AI agent advice including trend summary.

    **Response**
    .. code-block:: json

        {
            "latest_advice": { ... },
            "trend_summary": { ... },
            "active_rules_count": 6
        }
    """
    agent = _get_agent()
    if agent is None:
        return jsonify({"enabled": False, "error": "AI Agent is not enabled"}), 503

    return jsonify(
        {
            "latest_advice": agent.get_current_advice(),
            "trend_summary": agent.get_trend_summary(),
            "active_rules_count": agent.get_status().get("rules_count", 0),
        }
    )


@agent_bp.route("/api/agent_history", methods=["GET"])
def get_agent_history():
    """
    Return recent advice history.

    **Query params**: ``n`` (default 20, max 50).

    **Response**
    .. code-block:: json

        {
            "history": [ ... ],
            "count": 12
        }
    """
    agent = _get_agent()
    if agent is None:
        return jsonify({"enabled": False, "error": "AI Agent is not enabled"}), 503

    try:
        n = int(request.args.get("n", 20))
    except (ValueError, TypeError):
        n = 20
    n = max(1, min(n, 50))

    history = agent.get_advice_history(n)
    return jsonify({"history": history, "count": len(history)})


@agent_bp.route("/api/agent_rules", methods=["GET"])
def get_agent_rules():
    """
    Return metadata for all active decision rules.

    **Response**
    .. code-block:: json

        {
            "rules": [ {"id": "rule_001", "name": "...", "condition": {...}, ...} ],
            "count": 8
        }
    """
    agent = _get_agent()
    if agent is None:
        return jsonify({"enabled": False, "error": "AI Agent is not enabled"}), 503

    rules = agent.get_rules()
    return jsonify({"rules": rules, "count": len(rules)})


@agent_bp.route("/api/agent_status", methods=["GET"])
def get_agent_status():
    """
    Return lightweight agent status.

    **Response**
    .. code-block:: json

        {
            "enabled": true,
            "rules_count": 8,
            "history_size": 15,
            "latest_severity": "medium",
            "latest_condition": "Early Warning...",
            "trend": "degrading"
        }
    """
    agent = _get_agent()
    if agent is None:
        return jsonify({"enabled": False, "error": "AI Agent is not enabled"}), 503

    return jsonify(agent.get_status())
