"""SQLite 저장소와 FTS5 검색 색인 (설계 6절)."""
from __future__ import annotations

import sqlite3
import threading
from contextlib import contextmanager
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS companies (
  cik INTEGER PRIMARY KEY, ticker TEXT UNIQUE NOT NULL, name TEXT NOT NULL, registered_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS filings (
  cik INTEGER NOT NULL, accession TEXT NOT NULL, form TEXT, filing_date TEXT, report_date TEXT,
  acceptance_utc TEXT, primary_document TEXT, PRIMARY KEY (cik, accession));
CREATE TABLE IF NOT EXISTS documents (
  accession TEXT NOT NULL, cik INTEGER NOT NULL, ticker TEXT, form TEXT, report_date TEXT,
  available_at_utc TEXT, source_url TEXT, title TEXT, status TEXT NOT NULL, fail_reason TEXT,
  PRIMARY KEY (cik, accession));
CREATE TABLE IF NOT EXISTS passages (
  passage_id TEXT PRIMARY KEY, cik INTEGER NOT NULL, accession TEXT NOT NULL, section TEXT, seq INTEGER NOT NULL,
  text TEXT NOT NULL);
CREATE VIRTUAL TABLE IF NOT EXISTS passages_fts USING fts5(text, passage_id UNINDEXED, tokenize='porter unicode61');
CREATE TABLE IF NOT EXISTS facts (
  cik INTEGER NOT NULL, tag TEXT NOT NULL, unit TEXT NOT NULL, start TEXT, end TEXT NOT NULL, val REAL,
  accn TEXT NOT NULL, fy INTEGER, fp TEXT, form TEXT, frame TEXT, available_at_utc TEXT);
CREATE INDEX IF NOT EXISTS facts_by_company ON facts (cik, tag);
CREATE TABLE IF NOT EXISTS analysis_requests (
  analysis_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, mode TEXT NOT NULL, tickers TEXT NOT NULL,
  cutoff_utc TEXT NOT NULL, cutoff_kst TEXT NOT NULL, question TEXT NOT NULL, question_id TEXT, keywords TEXT,
  model TEXT, documents_searched INTEGER, recorded_cutoff_kst TEXT, verifier TEXT);
CREATE TABLE IF NOT EXISTS claims (
  claim_id TEXT PRIMARY KEY, analysis_id TEXT NOT NULL, seq INTEGER NOT NULL, kind TEXT NOT NULL,
  text TEXT NOT NULL, status TEXT);
CREATE TABLE IF NOT EXISTS citations (
  citation_id TEXT PRIMARY KEY, claim_id TEXT NOT NULL, cik INTEGER NOT NULL, accession TEXT NOT NULL,
  passage_id TEXT NOT NULL, cited_text TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS calc_records (
  calc_id TEXT PRIMARY KEY, analysis_id TEXT, created_at TEXT NOT NULL, cutoff_utc TEXT NOT NULL, company TEXT,
  view TEXT, metric TEXT, period TEXT, inputs TEXT NOT NULL, formula TEXT NOT NULL, unit TEXT,
  result REAL, status TEXT NOT NULL, reason TEXT, display TEXT);
CREATE TABLE IF NOT EXISTS job_failures (
  id INTEGER PRIMARY KEY AUTOINCREMENT, at TEXT NOT NULL, kind TEXT NOT NULL, target TEXT, reason TEXT);
CREATE TABLE IF NOT EXISTS conversations (
  conversation_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, mode TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS turns (
  turn_id TEXT PRIMARY KEY, conversation_id TEXT NOT NULL, seq INTEGER NOT NULL, created_at TEXT NOT NULL,
  question TEXT NOT NULL, question_id TEXT, tickers TEXT NOT NULL, cutoff_utc TEXT NOT NULL, cutoff_kst TEXT NOT NULL,
  status TEXT NOT NULL, analysis_id TEXT, message TEXT, detail TEXT,
  genui TEXT, calc_values TEXT, genui_dropped TEXT);
CREATE INDEX IF NOT EXISTS turns_by_conversation ON turns (conversation_id, seq);
"""


class Database:
    def __init__(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self._conn = sqlite3.connect(path, check_same_thread=False)
        self._conn.row_factory = sqlite3.Row
        self._lock = threading.RLock()
        with self._lock:
            self._conn.executescript(SCHEMA)
            self._conn.commit()

    @contextmanager
    def tx(self):
        with self._lock:
            try:
                yield self._conn
                self._conn.commit()
            except Exception:
                self._conn.rollback()
                raise

    def all(self, sql: str, params=()) -> list[dict]:
        with self._lock:
            return [dict(r) for r in self._conn.execute(sql, params).fetchall()]

    def one(self, sql: str, params=()) -> dict | None:
        with self._lock:
            row = self._conn.execute(sql, params).fetchone()
            return dict(row) if row else None

    def close(self) -> None:
        with self._lock:
            self._conn.close()
