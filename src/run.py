from __future__ import annotations

import time
from typing import Optional

from .config import load_config
from .detector import BypassDetector, DetectionResult, HogSvmDetector
from .slack_client import SlackClient
from .state_store import ProcessingState, StateStore
from .wyze_client import WyzeClient, WyzeEvent


def _build_detector(person_detection: bool, model: str, confidence: float):
    if not person_detection:
        return BypassDetector()
    # ここでは軽量スタブを返す。実運用では model に応じた実装に差し替え。
    return HogSvmDetector(confidence=confidence)


def _should_send(det: DetectionResult, threshold: float) -> bool:
    return det.has_person and det.confidence >= threshold


def main() -> int:
    cfg = load_config()

    slack = SlackClient(cfg.slack_bot_token)
    wyze = WyzeClient(cfg.wyze_email, cfg.wyze_password, cfg.wyze_totp_secret)
    store = StateStore(cfg.data_dir)
    state: ProcessingState = store.load()

    detector = _build_detector(cfg.person_detection, cfg.person_det_model, cfg.person_det_confidence)

    last_event_id: Optional[str] = state.last_event_id

    while True:
        try:
            for event in wyze.list_recent_events(limit=10):
                if last_event_id is not None and event.id == last_event_id:
                    break  # 以降は既処理とみなす

                image_bytes = wyze.download_image_bytes(event)
                if image_bytes is None:
                    continue

                # NOTE: 実装簡略化のため画像の ndarray 化は省略し、検知はバイパス/スタブ
                det = detector.detect(image_bytes)  # type: ignore[arg-type]
                if not _should_send(det, cfg.person_det_confidence):
                    continue

                comment = f"Wyze event {event.type} from {event.camera_name}"
                filename = f"{event.id}.jpg"
                res = slack.upload_file(cfg.slack_channel_id, image_bytes, filename, comment)
                if not res.ok:
                    # 軽微な失敗: 次ループへ（将来はリトライ/キュー）
                    continue

                last_event_id = event.id
                store.save(ProcessingState(last_event_id=last_event_id))

        except Exception:
            # ログシステム未導入のため握りつぶし（実運用ではログ/通知）
            pass

        time.sleep(cfg.poll_interval_seconds)

    # 到達しない
    # return 0


if __name__ == "__main__":
    raise SystemExit(main())


