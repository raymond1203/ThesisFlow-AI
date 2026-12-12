"""공시 원문 HTML → 본문 구간 (설계 4절 IngestService: 태그를 지운 본문을 문단·길이(약 1,500자)로 자르고 Item 제목을 섹션으로)."""
from __future__ import annotations

import re
from dataclasses import dataclass

from bs4 import BeautifulSoup

TARGET = 1500
LIMIT = 2000
ITEM = re.compile(r"^item\s+\d{1,2}[a-c]?\s*[.:\-—–]?\s*\S", re.IGNORECASE)
LETTERS = re.compile(r"[A-Za-z]")


@dataclass
class Chunk:
    section: str
    text: str


def visible_lines(html: str) -> list[str]:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "head", "title", "noscript"]):
        tag.decompose()
    for tag in soup.find_all(["ix:header"]):
        tag.decompose()
    for tag in soup.find_all(style=re.compile(r"display\s*:\s*none", re.IGNORECASE)):
        tag.decompose()
    for br in soup.find_all("br"):
        br.replace_with("\n")
    block = ["p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "table", "section"]
    for tag in soup.find_all(block):
        tag.insert_before("\n")
        tag.insert_after("\n")
    text = soup.get_text()
    lines = []
    for raw in text.split("\n"):
        line = re.sub(r"\s+", " ", raw.replace("\xa0", " ")).strip()
        if line:
            lines.append(line)
    return lines


def is_heading(line: str) -> bool:
    return len(line) <= 160 and bool(ITEM.match(line))


def is_prose(line: str) -> bool:
    return len(LETTERS.findall(line)) >= 20


def split_long(line: str) -> list[str]:
    if len(line) <= LIMIT:
        return [line]
    parts, current = [], ""
    for sentence in re.split(r"(?<=[.!?])\s+", line):
        while len(sentence) > LIMIT:
            head, sentence = sentence[:LIMIT], sentence[LIMIT:]
            if current:
                parts.append(current)
                current = ""
            parts.append(head)
        if current and len(current) + 1 + len(sentence) > TARGET:
            parts.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        parts.append(current)
    return parts


def chunk_document(html: str) -> list[Chunk]:
    chunks: list[Chunk] = []
    section = ""
    buffer: list[str] = []

    def flush() -> None:
        if buffer:
            chunks.append(Chunk(section=section, text="\n".join(buffer)))
            buffer.clear()

    for line in visible_lines(html):
        if is_heading(line):
            flush()
            section = line
            continue
        if not is_prose(line):
            continue
        for piece in split_long(line):
            if buffer and sum(len(b) + 1 for b in buffer) + len(piece) > TARGET:
                flush()
            buffer.append(piece)
    flush()
    return chunks
