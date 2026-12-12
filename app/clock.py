"""지금 시각과 기다리기. 시험에서는 가짜 시계로 바꾼다."""
from __future__ import annotations

import time


class SystemClock:
    def now(self) -> float:
        return time.time()

    def sleep(self, seconds: float) -> None:
        if seconds > 0:
            time.sleep(seconds)
