from __future__ import annotations

from typing import Optional
from datetime import datetime


class GitLabClient:
    def __init__(self, token: Optional[str] = None) -> None:
        self.token = token

    def fetch_last_push_datetime(self, username: str) -> Optional[datetime]:
        # Placeholder for future GitLab support.
        return None
