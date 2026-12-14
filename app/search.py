"""검색 (FR-03, FR-04): FTS5(BM25), 모든 질의에 availableAt ≤ cutoffAt 조건."""
from __future__ import annotations

import re
from dataclasses import dataclass

PER_COMPANY = 6
STOPWORDS = {"the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "by", "with", "is", "are", "was", "were",
             "what", "how", "why", "which", "its", "it", "as", "at", "be", "from", "that", "this"}


@dataclass
class SearchResult:
    passages: list[dict]
    documents_searched: int
    searched_accessions: list[str]


def fts_query(terms: str) -> str | None:
    words = [w for w in re.findall(r"[A-Za-z0-9]+", terms or "") if w.lower() not in STOPWORDS]
    seen, unique = set(), []
    for w in words:
        if w.lower() not in seen:
            seen.add(w.lower())
            unique.append(f'"{w}"')
    return " OR ".join(unique) if unique else None


class SearchService:
    def __init__(self, db) -> None:
        self.db = db

    def searchable_documents(self, tickers: list[str], cutoff_utc: str) -> list[dict]:
        marks = ",".join("?" * len(tickers))
        return self.db.all(
            f"SELECT * FROM documents WHERE ticker IN ({marks}) AND status='등록됨' AND available_at_utc <= ? "
            "ORDER BY available_at_utc", (*tickers, cutoff_utc))

    def search(self, terms: str, tickers: list[str], cutoff_utc: str, per_company: int = PER_COMPANY) -> SearchResult:
        docs = self.searchable_documents(tickers, cutoff_utc)
        query = fts_query(terms)
        passages: list[dict] = []
        if docs and query:
            for ticker in tickers:
                passages += self.db.all(
                    "SELECT p.passage_id, p.accession, p.section, p.seq, p.text, d.ticker, d.form, d.title, "
                    "d.available_at_utc, d.source_url, bm25(passages_fts) AS score "
                    "FROM passages_fts JOIN passages p ON p.passage_id = passages_fts.passage_id "
                    "JOIN documents d ON d.cik = p.cik AND d.accession = p.accession "
                    "WHERE passages_fts MATCH ? AND d.ticker = ? AND d.status='등록됨' AND d.available_at_utc <= ? "
                    "ORDER BY score LIMIT ?", (query, ticker, cutoff_utc, per_company))
        passages.sort(key=lambda p: p["score"])
        return SearchResult(passages=passages, documents_searched=len(docs),
                            searched_accessions=[d["accession"] for d in docs])
