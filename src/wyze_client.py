from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


@dataclass
class WyzeEvent:
    id: str
    camera_name: str
    timestamp_epoch_ms: int
    type: str  # e.g., 'motion', 'person'
    image_url: Optional[str] = None


class WyzeClient:
    """Wyze API client stub.

    実装方針:
    - 認証とトークン管理
    - イベント一覧の取得（最新→過去）
    - サムネイル/スナップショットのダウンロード
    現段階ではスタブとしてダミーデータを返します。
    """

    def __init__(self, email: str, password: str, totp_secret: Optional[str] = None) -> None:
        self._email = email
        self._password = password
        self._totp_secret = totp_secret

    def list_recent_events(self, limit: int = 10) -> Iterable[WyzeEvent]:
        # TODO: 本実装では Wyze API を呼び出して最新イベントを取得
        # ここではダミーを返す
        yield WyzeEvent(
            id="evt_dummy_1",
            camera_name="FrontDoor",
            timestamp_epoch_ms=0,
            type="person",
            image_url=None,
        )

    def download_image_bytes(self, event: WyzeEvent) -> Optional[bytes]:
        # TODO: 本実装では event.image_url などから画像を取得
        return None


