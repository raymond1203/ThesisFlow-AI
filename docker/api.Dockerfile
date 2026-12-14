# api 컨테이너 (설계 10.7): Python 3.12 + uv. 의존성은 uv.lock 그대로, 복사는 app/와 demo/만.
# Key·User-Agent는 이미지에 넣지 않고 compose의 env_file(없어도 됨)로만 받는다 (NFR-09).
FROM python:3.12.16-slim
COPY --from=ghcr.io/astral-sh/uv:0.11.21 /uv /bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=never PYTHONUNBUFFERED=1
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project
COPY app/ app/
COPY demo/ demo/
ENV PATH="/app/.venv/bin:$PATH" THESISFLOW_HOST=0.0.0.0 THESISFLOW_PORT=8000
EXPOSE 8000
CMD ["python", "-m", "app"]
