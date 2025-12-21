from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional
from zoneinfo import ZoneInfo

import yaml


@dataclass
class UserConfig:
    platform: str
    username: str


@dataclass
class DiscordConfig:
    webhook_url: Optional[str] = None


@dataclass
class AppConfig:
    users: List[UserConfig] = field(default_factory=list)
    thresholds: List[int] = field(default_factory=lambda: [7, 14, 30])
    discord: DiscordConfig = field(default_factory=DiscordConfig)
    timezone: str = "UTC"

    def tzinfo(self) -> ZoneInfo:
        return ZoneInfo(self.timezone)


def load_config(path: str | Path) -> AppConfig:
    config_path = Path(path)
    with config_path.open("r", encoding="utf-8") as f:
        raw = yaml.safe_load(f) or {}

    users = [UserConfig(**item) for item in raw.get("users", [])]
    thresholds = raw.get("thresholds", [7, 14, 30])
    thresholds = sorted({int(t) for t in thresholds})
    discord_cfg = DiscordConfig(**(raw.get("discord", {}) or {}))
    timezone = raw.get("timezone", "UTC")

    return AppConfig(
        users=users,
        thresholds=thresholds,
        discord=discord_cfg,
        timezone=timezone,
    )
