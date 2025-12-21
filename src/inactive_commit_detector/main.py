from __future__ import annotations

import argparse
import json
import os
from datetime import datetime, timezone
from typing import List

from .config import AppConfig, load_config
from .discord import send_notification
from .github import GitHubClient
from .gitlab import GitLabClient
from .model import ActivityResult


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="push/commit の非活動を検知して通知するツール")
    parser.add_argument(
        "--config",
        default="configs/example.yaml",
        help="設定ファイル（YAML）のパス",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Discord 通知を送らず出力のみ行う",
    )
    return parser.parse_args()


def build_clients() -> tuple[GitHubClient, GitLabClient]:
    github_token = os.environ.get("GITHUB_TOKEN")
    gitlab_token = os.environ.get("GITLAB_TOKEN")
    return GitHubClient(token=github_token), GitLabClient(token=gitlab_token)


def compute_inactive_days(last_activity_at: datetime | None, now: datetime) -> int | None:
    if not last_activity_at:
        return None
    delta = now - last_activity_at
    return int(delta.total_seconds() // 86400)


def determine_threshold(inactive_days: int | None, thresholds: List[int]) -> int | None:
    if inactive_days is None:
        return None
    exceeded = [t for t in thresholds if inactive_days >= t]
    return max(exceeded) if exceeded else None


def build_result(
    config: AppConfig,
    platform: str,
    username: str,
    last_activity_at: datetime | None,
) -> ActivityResult:
    now = datetime.now(timezone.utc).astimezone(config.tzinfo())
    if last_activity_at:
        last_activity_at = last_activity_at.astimezone(config.tzinfo())
    inactive_days = compute_inactive_days(last_activity_at, now)
    threshold = determine_threshold(inactive_days, config.thresholds)
    status: str
    if last_activity_at is None:
        status = "no_activity_data"
    elif threshold is None:
        status = "active"
    else:
        status = "inactive"
    return ActivityResult(
        platform=platform,
        username=username,
        last_activity_at=last_activity_at,
        inactive_days=inactive_days,
        status=status,
        exceeded_threshold=threshold,
    )


def collect_results(config: AppConfig) -> list[ActivityResult]:
    github_client, gitlab_client = build_clients()
    results: list[ActivityResult] = []
    for user in config.users:
        last_activity_at = None
        if user.platform.lower() == "github":
            last_activity_at = github_client.fetch_last_push_datetime(user.username)
        elif user.platform.lower() == "gitlab":
            last_activity_at = gitlab_client.fetch_last_push_datetime(user.username)
        result = build_result(config, user.platform, user.username, last_activity_at)
        results.append(result)
    return results


def notify_if_needed(
    results: list[ActivityResult], webhook_url: str | None, dry_run: bool
) -> bool:
    exceeded = [r for r in results if r.exceeded_threshold is not None]
    if not exceeded or dry_run:
        return True
    if not webhook_url:
        return False
    return send_notification(webhook_url, exceeded)


def print_results(results: list[ActivityResult]) -> None:
    for item in results:
        print(json.dumps(item.to_serializable(), ensure_ascii=False))


def main() -> int:
    args = parse_args()
    config = load_config(args.config)
    results = collect_results(config)
    print_results(results)

    webhook_url = config.discord.webhook_url or os.environ.get("DISCORD_WEBHOOK_URL")
    success = notify_if_needed(results, webhook_url, dry_run=args.dry_run)
    if not success:
        return 1

    exceeded = any(r.exceeded_threshold is not None for r in results)
    if exceeded:
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
