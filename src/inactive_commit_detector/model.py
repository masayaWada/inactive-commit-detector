from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class ActivityResult:
    platform: str
    username: str
    last_activity_at: Optional[datetime]
    inactive_days: Optional[int]
    status: str
    exceeded_threshold: Optional[int] = None

    def to_serializable(self) -> dict:
        return {
            "platform": self.platform,
            "username": self.username,
            "last_activity_at": self.last_activity_at.isoformat()
            if self.last_activity_at
            else None,
            "inactive_days": self.inactive_days,
            "status": self.status,
            "threshold": self.exceeded_threshold,
        }
