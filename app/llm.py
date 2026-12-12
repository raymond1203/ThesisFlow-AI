"""Claude 호출 경계 (IF-03). 응답을 앱이 쓰는 작은 형태로 바꾼다."""
from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Citation:
    cited_text: str
    source: str


@dataclass
class TextBlock:
    text: str
    citations: list[Citation] = field(default_factory=list)


@dataclass
class LLMResponse:
    stop_reason: str
    model: str
    blocks: list[TextBlock]


class LLMTimeout(Exception):
    pass


class LLMError(Exception):
    pass


FALLBACK_BETA = "server-side-fallback-2026-07-01"


class AnthropicLLM:
    """실제 모드의 Claude 호출. SDK의 자동 재시도는 끄고 IF-03의 1회 다시 요청만 쓴다."""

    def __init__(self, settings, logger=None, timeout: float = 180.0) -> None:
        import anthropic

        self._anthropic = anthropic
        self._client = anthropic.Anthropic(api_key=settings.anthropic_api_key, max_retries=0, timeout=timeout)
        self._log = logger
        self.fallbacks_enabled = True

    def create(self, purpose: str, **params) -> LLMResponse:
        anthropic = self._anthropic
        if not self.fallbacks_enabled:
            params = {k: v for k, v in params.items() if k != "fallbacks"}
            params["betas"] = [b for b in params.get("betas", []) if b != FALLBACK_BETA]
            if not params["betas"]:
                params.pop("betas")
        try:
            message = self._client.beta.messages.create(**params)
        except anthropic.APITimeoutError as exc:
            raise LLMTimeout(str(exc)) from exc
        except anthropic.BadRequestError as exc:
            text = str(exc).lower()
            if self.fallbacks_enabled and ("fallback" in text or "beta" in text):
                self.fallbacks_enabled = False
                if self._log:
                    self._log.warning("server-side fallbacks unavailable; disabled for this process")
            raise LLMError(f"HTTP 400 ({purpose})") from exc
        except anthropic.APIError as exc:
            raise LLMError(type(exc).__name__) from exc
        blocks = []
        for block in message.content:
            if getattr(block, "type", None) != "text":
                continue
            cites = []
            for c in getattr(block, "citations", None) or []:
                if getattr(c, "type", "") == "search_result_location":
                    cites.append(Citation(cited_text=c.cited_text, source=c.source))
            blocks.append(TextBlock(text=block.text, citations=cites))
        if self._log:
            self._log.info("claude call purpose=%s model=%s stop=%s blocks=%d", purpose, message.model,
                           message.stop_reason, len(blocks))
        return LLMResponse(stop_reason=message.stop_reason or "", model=message.model, blocks=blocks)
