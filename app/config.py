"""설정: 동작 방식(데모/실제)과 빠진 설정 이름 (FR-09, SRS 1.3, NFR-09)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Mapping

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MODEL = "claude-opus-5-5"
REQUIRED = ("ANTHROPIC_API_KEY", "SEC_USER_AGENT")


def has_contact(user_agent: str | None) -> bool:
    """연락처(이메일 주소)가 없는 SEC_USER_AGENT는 빠진 설정으로 본다 (R-07, D-45)."""
    return bool(user_agent) and "@" in user_agent


@dataclass(frozen=True)
class Settings:
    data_dir: Path
    demo_dir: Path
    model: str
    anthropic_api_key: str | None = field(default=None, repr=False)
    sec_user_agent: str | None = field(default=None, repr=False)

    @property
    def missing(self) -> list[str]:
        values = {"ANTHROPIC_API_KEY": self.anthropic_api_key,
                  "SEC_USER_AGENT": self.sec_user_agent if has_contact(self.sec_user_agent) else None}
        return [name for name in REQUIRED if not values[name]]

    @property
    def mode(self) -> str:
        return "demo" if self.missing else "real"


def load_settings(environ: Mapping[str, str], data_dir: Path | None = None, demo_dir: Path | None = None) -> Settings:
    def value(name: str) -> str | None:
        raw = (environ.get(name) or "").strip()
        return raw or None

    return Settings(
        data_dir=Path(data_dir) if data_dir else ROOT / "data",
        demo_dir=Path(demo_dir) if demo_dir else ROOT / "demo",
        model=value("THESISFLOW_MODEL") or DEFAULT_MODEL,
        anthropic_api_key=value("ANTHROPIC_API_KEY"),
        sec_user_agent=value("SEC_USER_AGENT"),
    )


def load_settings_from_env(data_dir: Path | None = None) -> Settings:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env", override=False)
    return load_settings(os.environ, data_dir=data_dir)
