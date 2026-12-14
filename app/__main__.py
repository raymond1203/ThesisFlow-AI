"""`uv run python -m app` 으로 http://127.0.0.1:8000 에 띄운다. .env의 설정을 읽는다(없으면 데모 모드)."""
from __future__ import annotations

import os

import uvicorn

from app.config import load_settings_from_env
from app.main import create_app


def main() -> None:
    settings = load_settings_from_env()
    port = int(os.environ.get("THESISFLOW_PORT", "8000"))
    host = os.environ.get("THESISFLOW_HOST", "127.0.0.1")   # Compose의 api 컨테이너만 0.0.0.0 (설계 10.7)
    print(f"ThesisFlow AI: {settings.mode} mode" + (f" (빠진 설정: {', '.join(settings.missing)})" if settings.missing else ""))
    print(f"http://127.0.0.1:{port}")
    uvicorn.run(create_app(settings), host=host, port=port, log_level="warning")


if __name__ == "__main__":
    main()
