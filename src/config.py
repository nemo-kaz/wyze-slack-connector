import os
from dataclasses import dataclass


def _bool(value: str | None, default: bool) -> bool:
    if value is None:
        return default
    return value.lower() in {"1", "true", "yes", "on"}


def _float(value: str | None, default: float) -> float:
    try:
        return float(value) if value is not None else default
    except ValueError:
        return default


def _int(value: str | None, default: int) -> int:
    try:
        return int(value) if value is not None else default
    except ValueError:
        return default


@dataclass(frozen=True)
class AppConfig:
    wyze_email: str
    wyze_password: str
    wyze_totp_secret: str | None
    slack_bot_token: str
    slack_channel_id: str
    poll_interval_seconds: int
    data_dir: str
    log_level: str
    person_detection: bool
    person_det_model: str
    person_det_confidence: float


def load_config() -> AppConfig:
    return AppConfig(
        wyze_email=os.getenv("WYZE_EMAIL", ""),
        wyze_password=os.getenv("WYZE_PASSWORD", ""),
        wyze_totp_secret=os.getenv("WYZE_TOTP_SECRET"),
        slack_bot_token=os.getenv("SLACK_BOT_TOKEN", ""),
        slack_channel_id=os.getenv("SLACK_CHANNEL_ID", ""),
        poll_interval_seconds=_int(os.getenv("POLL_INTERVAL_SECONDS"), 30),
        data_dir=os.getenv("DATA_DIR", ".data"),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
        person_detection=_bool(os.getenv("PERSON_DETECTION"), True),
        person_det_model=os.getenv("PERSON_DET_MODEL", "yolov5n"),
        person_det_confidence=_float(os.getenv("PERSON_DET_CONFIDENCE"), 0.45),
    )


