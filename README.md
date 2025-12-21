# Inactive Commit Detector

GitHub の push/commit 活動が何日途絶えているかを監視し、閾値を超えた場合は Discord に通知できるツールです。閾値超過時は CI で検知しやすいように終了コードも変わります。

## 機能
- ユーザーごとに最新の GitHub `PushEvent` を取得し、非活動日数を計算。
- 閾値方式で状態判定（最大で超えた値を記録し、active / inactive / no_activity_data を出力）。
- 標準出力にユーザーごとの JSON 行を出すため、ログ／集計が容易。
- 閾値超過ユーザーをまとめて Discord Webhook に通知可能（`--dry-run` で抑止可能）。
- GitHub Actions のスケジュール／PR／手動実行に対応したワークフローを同梱。

## 活動の定義と制約
- 活動は「push/commit 相当（GitHub の `PushEvent`）」のみをカウントします。PR 作成・レビュー、Issue、コメントなどは活動に含めません。
- GitHub Events API は直近のイベント（通常は最新 300 件程度）しか取得できません。その範囲に PushEvent が無い場合は `no_activity_data` として扱われ、長期未活動寄りの解釈になります。
- GitLab 対応はスタブです。`platform: gitlab` を指定したユーザーは現状すべて `no_activity_data` となります。

## インストール
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

## 設定ファイル
[`configs/example.yaml`](configs/example.yaml) を参考に YAML を用意します。

```yaml
users:
  - platform: github
    username: octocat
thresholds: [7, 14, 30]
timezone: Asia/Tokyo
discord:
  webhook_url: "${DISCORD_WEBHOOK_URL}"  # 環境変数でも上書き可
```

- `users`: 監視対象のアカウント一覧。現在は `platform: github` のみ実装済み。
- `thresholds`: 非活動日数の閾値リスト。超過した最大値が `threshold` として出力されます。
- `timezone`: タイムゾーン。表示や日数計算に使用します。
- `discord.webhook_url`: Discord Webhook。環境変数 `DISCORD_WEBHOOK_URL` でも指定できます。

### 環境変数
- `GITHUB_TOKEN`（任意）: GitHub API のレートリミット緩和用。必要に応じて設定。
- `DISCORD_WEBHOOK_URL`: Discord 送信先。設定ファイルよりこちらが優先されます。
- `GITLAB_TOKEN`: 将来の GitLab 対応向け（現状未使用）。

## CLI の使い方
```bash
python -m inactive_commit_detector --config configs/example.yaml
```

オプション:
- `--dry-run`: Discord 通知を送らずに標準出力のみ行います。

終了コード:
- `0`: 正常終了（閾値超過なし）。
- `2`: 閾値超過者あり。

## GitHub Actions
[`.github/workflows/inactive-commit-detector.yml`](.github/workflows/inactive-commit-detector.yml) で実行します。
- `pull_request`: 常に `--dry-run`（Discord 送信なし）。
- `schedule`: Discord に通知（`DISCORD_WEBHOOK_URL` 必須）。
- `workflow_dispatch`: `inputs.dry_run` が `true` のときのみ `--dry-run`。

必要なシークレット:
- `DISCORD_WEBHOOK_URL`
- `GITHUB_TOKEN`（リポジトリデフォルトトークンで可）

> フォークされた Pull Request にはリポジトリシークレットが渡らないため、常に `--dry-run` で Discord 送信は行われません。

## 出力形式
各ユーザーの結果を 1 行の JSON として標準出力します。

```json
{"platform": "github", "username": "octocat", "last_activity_at": "2024-03-01T12:00:00+09:00", "inactive_days": 10, "status": "inactive", "threshold": 7}
```

フィールド:
- `last_activity_at`: タイムゾーン適用済みの最終活動時刻。取得できない場合は `null`。
- `inactive_days`: 最終活動からの経過日数（整数）。取得できない場合は `null`。
- `status`: `active` / `inactive` / `no_activity_data`。
- `threshold`: 超過した最大閾値。未超過の場合は `null`。

## 開発メモ
- Python 3.11+ で動作確認。Python 3.15 での利用を想定した構文にしています。
- PushEvent のみを活動として扱います。他のイベント種別は明示的に無視しています。
