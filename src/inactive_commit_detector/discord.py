from __future__ import annotations

from typing import Iterable

import requests

from .model import ActivityResult

TITLE = "Inactive Commit Alert"


def format_message(results: Iterable[ActivityResult]) -> str:
    lines = [TITLE]
    for item in results:
        last_activity = item.last_activity_at.isoformat() if item.last_activity_at else "N/A"
        threshold = item.exceeded_threshold or "-"
        lines.append(
            f"- {item.platform} / {item.username}: inactive {item.inactive_days} days, "
            f"last_activity: {last_activity}, threshold: {threshold}"
        )
    return "\n".join(lines)


def send_notification(webhook_url: str, results: Iterable[ActivityResult]) -> bool:
    payload = {"content": format_message(results)}
    try:
        resp = requests.post(webhook_url, json=payload, timeout=10)
        resp.raise_for_status()
        return True
    except requests.RequestException:
        return False
