from __future__ import annotations

import json
import mimetypes
from dataclasses import dataclass
from typing import Optional

import requests


SLACK_API_BASE = "https://slack.com/api"


@dataclass
class SlackResult:
    ok: bool
    status: int
    body: dict
    error: Optional[str] = None


class SlackClient:
    def __init__(self, bot_token: str) -> None:
        self._token = bot_token

    def _headers(self) -> dict:
        return {
            "Authorization": f"Bearer {self._token}",
        }

    def post_message(self, channel: str, text: str) -> SlackResult:
        url = f"{SLACK_API_BASE}/chat.postMessage"
        resp = requests.post(
            url,
            headers={**self._headers(), "Content-Type": "application/json; charset=utf-8"},
            data=json.dumps({"channel": channel, "text": text}),
            timeout=30,
        )
        body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
        return SlackResult(ok=bool(body.get("ok")), status=resp.status_code, body=body, error=body.get("error"))

    def upload_file(self, channel: str, file_bytes: bytes, filename: str, initial_comment: str = "") -> SlackResult:
        url = f"{SLACK_API_BASE}/files.upload"
        mime, _ = mimetypes.guess_type(filename)
        files = {
            "file": (filename, file_bytes, mime or "application/octet-stream"),
        }
        data = {"channels": channel}
        if initial_comment:
            data["initial_comment"] = initial_comment

        resp = requests.post(
            url,
            headers=self._headers(),
            data=data,
            files=files,
            timeout=60,
        )
        body = resp.json() if resp.headers.get("content-type", "").startswith("application/json") else {}
        return SlackResult(ok=bool(body.get("ok")), status=resp.status_code, body=body, error=body.get("error"))


