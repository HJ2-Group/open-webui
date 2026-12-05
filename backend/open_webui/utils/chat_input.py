"""Validation helpers for chat completion request bodies."""

from __future__ import annotations

from typing import Any, Mapping

from fastapi import HTTPException


def normalize_chat_messages(form_data: Mapping[str, Any]) -> list[dict[str, Any]]:
    """Normalize the UI's null/omitted history field without duplicating its turn.

    Open WebUI's browser sends the new turn in ``user_message`` and may send
    ``messages`` as null or omit it entirely. The route persists that turn and
    the middleware reloads the saved conversation. This helper deliberately
    does not append ``user_message`` to ``messages``.
    """
    value = form_data.get('messages')
    if value is None:
        return []
    if not isinstance(value, list):
        raise HTTPException(status_code=400, detail="messages must be an array or null")
    if any(not isinstance(message, dict) for message in value):
        raise HTTPException(status_code=400, detail="each messages entry must be an object")
    return value


def apply_model_background_task_policy(
    tasks: dict[str, Any] | None, model_params: Mapping[str, Any] | None
) -> dict[str, Any] | None:
    """Apply opt-in model policy to background tasks without affecting other models."""
    if not isinstance(tasks, dict):
        return tasks
    if (model_params or {}).get('disable_follow_up_generation') is True:
        tasks.pop('follow_up_generation', None)
    return tasks or None
