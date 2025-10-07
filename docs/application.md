## アプリケーション概要

`wyze-slack-connector` は、Wyze カメラが検知・保存した画像（またはクリップ）を取得し、指定した Slack チャンネルへ自動で転送するためのコネクタです。自宅の Raspberry Pi 4 上での常時稼働を想定しています。
また人物検知機能を持ち、部分的にも人が映っていない画像は Slack 転送しません。
また人物検知機能を持ち、部分的にも人が映っていない画像はslack転送しません。

### できること
- Wyze カメラのイベント検知に応じて画像を取得
- 取得した画像/サムネイルを Slack に投稿（メッセージ本文・スレッド・メンションに対応予定）
- フィルタリング（カメラ別・イベント種別・時間帯のしきい値など）
- 再送リトライ・簡易的な永続キュー（将来拡張）
- 人物検知による自動フィルタリング（人が映っていない画像は送信しない）

### 想定動作環境
- Raspberry Pi 4（64bit OS 推奨）
- Python 3.11 以降
- Wyze アカウント（クラウド API 利用）
- Slack ワークスペースおよび Slack App（Bot トークン）

## 全体アーキテクチャ

1. スケジューラまたは長寿命ワーカーが Wyze API をポーリング
2. 新規イベントを検出し、重複を排除
3. 対象イベントの画像/サムネイルをダウンロード
4. Slack Web API でチャンネルに画像と本文を投稿
5. メタデータ（最終処理イベント ID など）をローカルに保存

将来的に、Webhook や MQTT によるイベント駆動にも対応可能な設計を目指します。

## セットアップ

### 1) 依存関係のインストール
```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\\Scripts\\Activate.ps1
pip install -U pip
pip install -r requirements.txt  # 未作成の場合は後述の「開発者向け」参照
```

### 2) 環境変数の設定
`.env` をプロジェクト直下に作成し、以下を設定してください。

```
WYZE_EMAIL=あなたのWyzeメール
WYZE_PASSWORD=あなたのWyzeパスワード
WYZE_TOTP_SECRET=（2FA 使用時。未使用なら空）
SLACK_BOT_TOKEN=xoxb-...
SLACK_CHANNEL_ID=CXXXXXXXX
POLL_INTERVAL_SECONDS=30
DATA_DIR=.data
LOG_LEVEL=INFO
PERSON_DETECTION=on  # on/off（人物検知を有効にするか）
PERSON_DET_MODEL=yolov5n  # 例: yolov5n, yolov5s, yolov8n など
PERSON_DET_CONFIDENCE=0.45  # 0.0-1.0（しきい値）
```

補足:
- `WYZE_TOTP_SECRET` は Wyze 2FA を TOTP で使用している場合のみ必要です。
- `SLACK_CHANNEL_ID` は投稿先のチャンネル ID を指定してください。
- `DATA_DIR` は最終イベント ID やキャッシュを保存するローカルディレクトリです。
- `PERSON_DETECTION` は人物検知の有効/無効を切り替えます。
- `PERSON_DET_MODEL` は軽量モデル推奨（Raspberry Pi では `yolov5n` など）。
- `PERSON_DET_CONFIDENCE` は送信判定のしきい値です。

### 3) Wyze 側の準備
- Wyze アカウントのメール/パスワードを確認
- 2FA 利用時は TOTP シークレットを取得（自己責任）
- カメラ側の人物検知（Person Detection）が有効であれば、イベント種別のフィルタに利用可能です

### 4) Slack 側の準備
- Slack App を作成し、Bot Token Scopes に以下を付与（目安）
  - `chat:write`
  - `files:write`
  - `channels:read` または `groups:read`（投稿先がプライベートの場合は追加権限も）
- アプリをワークスペースにインストールし、`SLACK_BOT_TOKEN` と `SLACK_CHANNEL_ID` を控える

## 使い方

### 開発/手動実行
```bash
python -m wyze_slack_connector.run
```

### 常時稼働（Raspberry Pi）
systemd の例（`/etc/systemd/system/wyze-slack-connector.service`）:
```
[Unit]
Description=Wyze to Slack Connector
After=network-online.target

[Service]
Type=simple
User=pi
WorkingDirectory=/home/pi/wyze-slack-connector
Environment=PYTHONUNBUFFERED=1
ExecStart=/home/pi/wyze-slack-connector/.venv/bin/python -m wyze_slack_connector.run
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable wyze-slack-connector
sudo systemctl start wyze-slack-connector
sudo systemctl status wyze-slack-connector
```

## 設定項目（環境変数）
- `WYZE_EMAIL` / `WYZE_PASSWORD`: Wyze 認証情報
- `WYZE_TOTP_SECRET`: 2FA 使用時の TOTP シークレット
- `SLACK_BOT_TOKEN`: Slack Bot トークン（`xoxb-`）
- `SLACK_CHANNEL_ID`: 投稿先チャンネル ID
- `POLL_INTERVAL_SECONDS`: ポーリング間隔（秒）
- `DATA_DIR`: 状態保存用ディレクトリ
- `LOG_LEVEL`: `DEBUG`/`INFO`/`WARNING`/`ERROR`
- `PERSON_DETECTION`: on/off。人物が検出されない画像は送信しない
- `PERSON_DET_MODEL`: 使用する人物検知モデル（軽量モデル推奨）
- `PERSON_DET_CONFIDENCE`: 送信判定のしきい値（0-1）

## トラブルシューティング
- 認証失敗: 資格情報・2FA 設定を再確認。Wyze 側のブロックがないかも確認
- 画像未取得: カメラのイベント保存設定と Wyze クラウドの状態を確認
- Slack 投稿失敗: トークン・権限・チャンネル ID を見直し、レート制限に注意
- ネットワーク不安定: `Restart=always` と短い `RestartSec` を推奨
- 人物誤検出/未検出: しきい値 `PERSON_DET_CONFIDENCE` を調整。暗所・逆光では精度低下
- 処理が重い: モデルをより軽量（`yolov5n`）へ変更、ポーリング間隔を延長

## セキュリティ注意点
- 資格情報は `.env` やシークレットマネージャで安全に管理
- リポジトリに平文の認証情報を含めない
- 公開環境ではログレベルに注意（個人情報を出力しない）

## 今後の拡張
- Webhook/MQTT ベースのイベント駆動
- クリップ動画の自動要約/モーション検知領域のフィルタ
- 送信キューの永続化、重複排除の高信頼化
- 設定 UI / CLI の整備

## ライセンス
本プロジェクトは `LICENSE` の内容に従います。
