"""시각 규칙: 저장은 UTC ISO(초 단위), 입력·표시는 KST (FR-03, Q-08, 설계 6절)."""
from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))
CUTOFF_PATTERN = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2}$")


class CutoffFormatError(ValueError):
    pass


def parse_cutoff_kst(text: str) -> datetime:
    if not CUTOFF_PATTERN.match(text or ""):
        raise CutoffFormatError(text)
    try:
        return datetime.strptime(text, "%Y-%m-%d %H:%M").replace(tzinfo=KST).astimezone(timezone.utc)
    except ValueError as exc:
        raise CutoffFormatError(text) from exc


def parse_utc(text: str) -> datetime:
    return datetime.fromisoformat(text.replace("Z", "+00:00")).astimezone(timezone.utc)


def utc_iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).replace(microsecond=0).strftime("%Y-%m-%dT%H:%M:%SZ")


def sec_acceptance_to_utc(text: str) -> str | None:
    if not text:
        return None
    try:
        return utc_iso(parse_utc(text))
    except ValueError:
        return None


def kst_minute(moment: datetime) -> str:
    return moment.astimezone(KST).strftime("%Y-%m-%d %H:%M")


def kst_display(utc_text: str) -> str:
    return parse_utc(utc_text).astimezone(KST).strftime("%Y-%m-%d %H:%M:%S KST")


def epoch_to_utc(seconds: float) -> datetime:
    return datetime.fromtimestamp(seconds, timezone.utc)
