from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


class Image(Protocol):
    """Minimal image protocol for detectors.

    Implementations may be numpy arrays (H, W, C) in RGB order.
    """


@dataclass
class DetectionResult:
    has_person: bool
    confidence: float


class PersonDetector(Protocol):
    def detect(self, image: Image) -> DetectionResult:  # noqa: D401
        """Return person presence with confidence."""


class BypassDetector:
    """Detector that always returns person present above threshold when enabled.

    Useful for development on devices without ML runtime. If used, set
    confidence to 1.0 to pass images through.
    """

    def detect(self, image: Image) -> DetectionResult:  # type: ignore[override]
        return DetectionResult(has_person=True, confidence=1.0)


class HogSvmDetector:
    """Lightweight detector placeholder.

    NOTE: For simplicity and to avoid heavy deps, this is a stub that always
    returns False. Replace with OpenCV HOG+SVM or a small NN as needed.
    """

    def __init__(self, confidence: float = 0.45) -> None:
        self._conf = confidence

    def detect(self, image: Image) -> DetectionResult:  # type: ignore[override]
        # Placeholder: no detection performed
        return DetectionResult(has_person=False, confidence=0.0)


