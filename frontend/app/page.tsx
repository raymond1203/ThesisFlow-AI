"use client";

// 채팅창 한 페이지 (IF-01 M2, FR-12, 설계 10.6). 요소 이름은 설계 10.6의 약속이다.
import { FormEvent, Fragment, useCallback, useEffect, useState } from "react";
import {
  CONVERSATION_KEY,
  Citation,
  DemoQuestion,
  Passage,
  STAGE_TEXT,
  Status,
  Turn,
  inputProblem,
  kstNow,
  readEvents,
  shortSection,
  splitCited,
  tickerList,
} from "../lib/chat";
import { GenUITable } from "../lib/genui";

type Opened = { key: string; cited: string; passage: Passage };

async function json<T>(res: Response): Promise<T & { error?: string }> {
  try {
    return await res.json();
  } catch {
    return { error: `응답을 읽지 못함 (HTTP ${res.status})` } as T & { error?: string };
  }
}

export default function ChatPage() {
  const [status, setStatus] = useState<Status | null>(null);
  const [questions, setQuestions] = useState<DemoQuestion[]>([]);
  const [conversationId, setConversationId] = useState<string | null>(null);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [pending, setPending] = useState<string | null>(null);
  const [stage, setStage] = useState<string | null>(null);
  const [selected, setSelected] = useState<DemoQuestion | null>(null);
  const [tickers, setTickers] = useState("");
  const [cutoff, setCutoff] = useState("");
  const [question, setQuestion] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);
  const [opened, setOpened] = useState<Opened | null>(null);
  const demo = status?.mode === "demo";

  useEffect(() => {
    (async () => {
      const res = await fetch("/api/status", { cache: "no-store" });
      const st = await json<Status>(res);
      if (!res.ok || (st.mode !== "demo" && st.mode !== "real")) {
        setError(`처리 서버(api)에 닿지 못함 (HTTP ${res.status}${st.error ? `, ${st.error}` : ""})`);
        return;
      }
      setStatus(st);
      if (st.mode === "demo") {
        const qs = await json<DemoQuestion[]>(await fetch("/api/demo/questions", { cache: "no-store" }));
        setQuestions(Array.isArray(qs) ? qs : []);
      } else {
        setCutoff(kstNow());
      }
      const saved = window.localStorage.getItem(CONVERSATION_KEY);
      if (saved) {
        const res = await fetch(`/api/chat/conversations/${encodeURIComponent(saved)}`, { cache: "no-store" });
        if (res.ok) {
          const data = await json<{ turns: Turn[] }>(res);
          setConversationId(saved);
          setTurns(data.turns ?? []);
        } else if (res.status === 404) {
          window.localStorage.removeItem(CONVERSATION_KEY);
        }
      }
    })().catch(() => setError("처리 서버(api)에 닿지 못함"));
  }, []);

  const choose = (q: DemoQuestion) => {
    setSelected(q);
    setQuestion(q.question);
    setTickers(q.tickers.join(", "));
    setCutoff([...q.cutoffs].sort().at(-1) ?? "");
    setError("");
  };

  const newConversation = async (): Promise<string> => {
    const data = await json<{ conversation_id: string }>(await fetch("/api/chat/conversations", { method: "POST" }));
    if (!data.conversation_id) throw new Error(data.error ?? "대화를 만들지 못함");
    window.localStorage.setItem(CONVERSATION_KEY, data.conversation_id);
    setConversationId(data.conversation_id);
    return data.conversation_id;
  };

  const postTurn = async (id: string, body: object) =>
    fetch(`/api/chat/conversations/${encodeURIComponent(id)}/turns`, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify(body),
    });

  const send = async (event: FormEvent) => {
    event.preventDefault();
    if (busy || !status) return;
    const names = demo ? selected?.tickers ?? [] : tickerList(tickers);
    const problem = inputProblem({ demo, selected, question, tickers: names, cutoff });
    if (problem) {
      setError(problem);
      return;
    }
    setError("");
    setBusy(true);
    const asked = question.trim();
    const body = demo
      ? { question: asked, question_id: selected?.id, tickers: [], cutoff: cutoff.trim() }
      : { question: asked, tickers: names, cutoff: cutoff.trim() };
    try {
      let id = conversationId ?? (await newConversation());
      let res = await postTurn(id, body);
      if (!res.ok || !res.body) {
        const data = await json<{ kind?: string }>(res);
        if (res.status !== 404 || data.kind !== "conversation") {
          setError(data.error ?? `요청 실패 (HTTP ${res.status})`);
          return;
        }
        window.localStorage.removeItem(CONVERSATION_KEY);
        setTurns([]);
        id = await newConversation();
        res = await postTurn(id, body);
        if (!res.ok || !res.body) {
          const again = await json<object>(res);
          setError(again.error ?? `요청 실패 (HTTP ${res.status})`);
          return;
        }
      }
      setPending(asked);
      setStage(null);
      let finished = false;
      for await (const ev of readEvents(res.body)) {
        if (ev.type === "stage") setStage(ev.stage);
        else if (ev.type === "answer") {
          finished = true;
          setPending(null);
          setTurns((t) => [...t, ev.turn]);
        } else if (ev.type === "error") {
          finished = true;
          setPending(null);
          setError(ev.message);
          setTurns((t) => [...t, failedTurn(asked, names, cutoff.trim(), ev.message, selected?.id ?? null)]);
        }
      }
      if (!finished) {
        setError("답을 받지 못함 (응답 흐름이 끊김). 다시 보내 보세요");
        return;
      }
      setQuestion("");
      if (demo) {
        setSelected(null);
        setTickers("");
        setCutoff("");
      }
    } catch (exc) {
      setError(exc instanceof Error ? exc.message : "보내지 못함");
    } finally {
      setPending(null);
      setStage(null);
      setBusy(false);
    }
  };

  const openCitation = useCallback(async (key: string, c: Citation) => {
    const res = await fetch(`/api/passages/${encodeURIComponent(c.passage_id)}`, { cache: "no-store" });
    const data = await json<Passage>(res);
    if (!res.ok) {
      setError(data.error ?? "원문 구간을 열지 못함");
      return;
    }
    setOpened({ key, cited: c.cited_text, passage: data });
  }, []);

  return (
    <div className="shell">
      <header id="mode-banner" className={demo ? "banner demo" : "banner real"}>
        {status === null ? null : demo ? (
          <>
            <strong>데모 모드</strong> — 녹화된 답과 저장된 공시만 씀 (네트워크 없음). 빠진 설정:{" "}
            <code>{status.missing.join(", ")}</code>
          </>
        ) : (
          <>
            <strong>실제 모드</strong> — SEC EDGAR와 Claude({status.model})를 부름
          </>
        )}
      </header>

      <div className="layout">
        <main className="chat">
          <section id="chat-log" aria-live="polite">
            {turns.length === 0 && !pending && (
              <p className="empty">
                {demo ? "아래 제안에서 질문을 골라 보내 보세요." : "종목과 기준 시각을 고르고 공시에 대해 물어보세요."}
              </p>
            )}
            {turns.map((t) => (
              <Fragment key={t.turn_id}>
                <UserMessage question={t.question} tickers={t.tickers} cutoff={t.cutoff_kst} />
                <AnswerMessage turn={t} opened={opened?.key ?? null} onCite={openCitation} />
              </Fragment>
            ))}
            {pending && <UserMessage question={pending} tickers={demo ? selected?.tickers ?? [] : tickerList(tickers)} cutoff={cutoff} />}
          </section>

          <p id="progress" hidden={!pending} aria-live="polite">
            {pending ? `${STAGE_TEXT[stage ?? "searching"] ?? "처리 중"}…` : ""}
          </p>

          <div className="dock">
          {demo && (
            <ul className="suggestions" aria-label="고정 질문 제안">
              {questions.map((q) => (
                <li key={q.id}>
                  <button
                    type="button"
                    className={selected?.id === q.id ? "suggestion chosen" : "suggestion"}
                    data-question-id={q.id}
                    onClick={() => choose(q)}
                    disabled={busy}
                  >
                    {q.question}
                    <span className="suggestion-tickers">{q.tickers.join(" · ")}</span>
                  </button>
                </li>
              ))}
            </ul>
          )}

          <form className="composer-box" onSubmit={send}>
            <div className="chips">
              <label className="chip">
                <span>종목</span>
                <input
                  id="chip-tickers"
                  value={tickers}
                  readOnly={demo}
                  placeholder={demo ? "제안을 고르면 정해짐" : "예: NVDA, AMD"}
                  onChange={(e) => setTickers(e.target.value)}
                />
              </label>
              <label className="chip">
                <span>기준 시각</span>
                {demo ? (
                  <select id="chip-cutoff" value={cutoff} onChange={(e) => setCutoff(e.target.value)}>
                    {(selected?.cutoffs ?? []).map((c) => (
                      <option key={c} value={c}>
                        {c} KST
                      </option>
                    ))}
                  </select>
                ) : (
                  <input id="chip-cutoff" value={cutoff} onChange={(e) => setCutoff(e.target.value)} placeholder="YYYY-MM-DD HH:MM" />
                )}
                <span className="unit">KST</span>
              </label>
            </div>
            <div className="composer-row">
              <textarea
                id="composer"
                rows={2}
                value={question}
                placeholder={demo ? "제안을 고르면 질문이 들어갑니다" : "공시에 대해 물어보세요"}
                onChange={(e) => setQuestion(e.target.value)}
                onKeyDown={(e) => {
                  if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) {
                    e.preventDefault();
                    e.currentTarget.form?.requestSubmit();
                  }
                }}
              />
              <button id="send" type="submit" disabled={busy || !status}>
                {busy ? "처리 중…" : "보내기"}
              </button>
            </div>
            <p id="composer-error" role="alert" hidden={!error}>
              {error}
            </p>
          </form>
          </div>
        </main>

        <aside className="source">
          <section id="passage-panel" hidden={!opened} aria-label="원문 구간">
            {opened && (
              <>
                <div className="panel-head">
                  <h2 className="passage-title">{opened.passage.title}</h2>
                  <button type="button" className="close" onClick={() => setOpened(null)} aria-label="원문 닫기">
                    ×
                  </button>
                </div>
                <p className="passage-time">
                  공개 시각 {opened.passage.available_at_kst} · 문서 {opened.passage.accession}
                </p>
                <p className="passage-section">{opened.passage.section ?? ""}</p>
                <PassageText text={opened.passage.text} cited={opened.cited} />
                <a className="passage-link" href={opened.passage.source_url} target="_blank" rel="noopener noreferrer">
                  SEC 원문 열기
                </a>
              </>
            )}
          </section>
          {!opened && <p id="source-empty">답의 출처 단추를 누르면 공시 원문 구간이 여기 열립니다.</p>}
        </aside>
      </div>
    </div>
  );
}

function failedTurn(question: string, tickers: string[], cutoff: string, message: string, questionId: string | null): Turn {
  return {
    turn_id: `failed-${Date.now()}`,
    seq: 0,
    question,
    question_id: questionId,
    tickers,
    cutoff_kst: cutoff,
    status: "failed",
    message,
    detail: null,
    answer: null,
    genui: null,
    calc_values: null,
    genui_dropped: null,
  };
}

function UserMessage({ question, tickers, cutoff }: { question: string; tickers: string[]; cutoff: string }) {
  return (
    <div className="msg-user">
      <p className="msg-question">{question}</p>
      <p className="msg-meta">
        {tickers.join(", ")} · 기준 시각 {cutoff} KST
      </p>
    </div>
  );
}

function AnswerMessage({ turn, opened, onCite }: { turn: Turn; opened: string | null; onCite: (key: string, c: Citation) => void }) {
  if (turn.status === "failed" || !turn.answer) {
    const noEvidence = turn.status === "no_evidence";
    return (
      <div className={noEvidence ? "msg-answer no-evidence" : "msg-answer failed"}>
        <p className="answer-title">{noEvidence ? "근거를 찾지 못함" : "답을 만들지 못함"}</p>
        <p className="msg-meta">
          {noEvidence
            ? `기준 시각 ${turn.cutoff_kst} KST 이전 공시 ${turn.detail?.documents_searched ?? 0}건을 검색했지만 관련 구간이 없어 답을 만들지 않았습니다.`
            : turn.message}
        </p>
      </div>
    );
  }
  const a = turn.answer;
  const v = a.verifier;
  return (
    <div className="msg-answer">
      <p className="msg-meta">
        기준 시각 {a.cutoff_kst} KST · 검색한 공시 {a.documents_searched}건 · 모델 {a.model}
        {a.recorded_cutoff_kst ? ` (녹화 기준 시각 ${a.recorded_cutoff_kst} KST)` : ""}
      </p>
      {v && (
        <p className="verifier-note">
          검사기: 원문에 없거나 기준 시각 뒤 문서를 가리킨 인용 <b>{v.removed_citations}</b>개 지움, 계산 기록과 맞지 않는 수치{" "}
          <b>{v.replaced_numbers}</b>개 바꿈, 확인이 필요한 사실 주장 <b>{v.unverified_facts}</b>개
        </p>
      )}
      <ol className="claims">
        {a.claims.map((claim) => (
          <li key={claim.claim_id} className={`claim kind-${claim.kind}`}>
            <span className="kind">{claim.kind}</span>
            <div>
              <p className="claim-text">
                {claim.text}
                {claim.status === "확인필요" && <span className="claim-flag">확인 필요</span>}
              </p>
              {claim.citations.length > 0 && (
                <div className="citations">
                  {claim.citations.map((c, i) => {
                    const key = `${claim.claim_id}-${i}`;
                    return (
                      <button
                        key={key}
                        type="button"
                        className="citation"
                        aria-pressed={opened === key}
                        data-passage={c.passage_id}
                        title={c.cited_text}
                        onClick={() => onCite(key, c)}
                      >
                        {c.title}
                        {c.section ? ` · ${shortSection(c.section)}` : ""}
                      </button>
                    );
                  })}
                </div>
              )}
            </div>
          </li>
        ))}
      </ol>
      {turn.genui && turn.calc_values && <GenUITable program={turn.genui} values={turn.calc_values} />}
    </div>
  );
}

function PassageText({ text, cited }: { text: string; cited: string }) {
  const parts = splitCited(text, cited);
  useEffect(() => {
    const box = document.querySelector<HTMLElement>(".source");
    const mark = document.querySelector<HTMLElement>("#passage-panel mark");
    if (box && mark) box.scrollTop = Math.max(0, mark.offsetTop - box.clientHeight / 3);
  }, [text, cited]);
  return (
    <p className="passage-text">
      {parts.length === 3 ? (
        <>
          {parts[0]}
          <mark>{parts[1]}</mark>
          {parts[2]}
        </>
      ) : (
        text
      )}
    </p>
  );
}
