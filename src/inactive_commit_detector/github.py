from __future__ import annotations

from datetime import datetime, timezone
from typing import Optional

import requests

API_BASE = "https://api.github.com"


class GitHubClient:
    def __init__(self, token: Optional[str] = None) -> None:
        self.token = token
        self.session = requests.Session()
        self.session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "User-Agent": "inactive-commit-detector",
            }
        )
        if token:
            self.session.headers["Authorization"] = f"Bearer {token}"

    def fetch_last_push_datetime(self, username: str) -> Optional[datetime]:
        """指定ユーザーの最新 PushEvent 発生日時を返す。"""

        url = f"{API_BASE}/users/{username}/events"
        try:
            resp = self.session.get(url, params={"per_page": 100}, timeout=15)
            resp.raise_for_status()
        except requests.RequestException:
            return None

        events = resp.json()
        for event in events:
            if event.get("type") != "PushEvent":
                continue
            created = event.get("created_at")
            if not created:
                continue
            try:
                return datetime.fromisoformat(created.replace("Z", "+00:00")).astimezone(
                    timezone.utc
                )
            except ValueError:
                continue
        return None
