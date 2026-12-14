// 채팅창이 쓰는 자료 모양과 도우미 (설계 10.4·10.6). 값을 계산하지 않고 서버가 준 것을 그린다.

export type Status = { mode: "demo" | "real"; missing: string[]; model: string };
export type DemoQuestion = { id: string; question: string; tickers: string[]; cutoffs: string[] };

export type Citation = {
  passage_id: string;
  accession: string;
  cited_text: string;
  title: string;
  section: string | null;
  source_url: string;
  available_at_kst: string;
};
export type Claim = { claim_id: string; seq: number; kind: string; text: string; status: string | null; citations: Citation[] };
export type Verifier = { removed_citations: number; replaced_numbers: number; unverified_facts: number };
export type Analysis = {
  analysis_id: string;
  model: string;
  cutoff_kst: string;
  recorded_cutoff_kst: string | null;
  documents_searched: number;
  verifier: Verifier;
  claims: Claim[];
};
export type Turn = {
  turn_id: string;
  seq: number;
  question: string;
  question_id: string | null;
  tickers: string[];
  cutoff_kst: string;
  status: "ok" | "no_evidence" | "failed";
  message: string | null;
  detail: { keywords?: string; documents_searched?: number } | null;
  answer: Analysis | null;
  genui: string | null;
  calc_values: Record<string, { calc_id: string; display: string; status: string }> | null;
  genui_dropped: string | null;
};
export type Passage = {
  passage_id: string;
  accession: string;
  section: string | null;
  text: string;
  title: string;
  available_at_kst: string;
  source_url: string;
};

export type StreamEvent =
  | { type: "stage"; stage: "searching" | "writing" | "checking" }
  | { type: "answer"; turn: Turn }
  | { type: "error"; stage: string; message: string };

export const STAGE_TEXT: Record<string, string> = {
  searching: "검색 중",
  writing: "답 쓰는 중",
  checking: "검사 중",
};

export const CONVERSATION_KEY = "thesisflow.conversation";

// NDJSON 응답 본문을 줄마다 사건 하나로 읽는다.
export async function* readEvents(body: ReadableStream<Uint8Array>): AsyncGenerator<StreamEvent> {
  const reader = body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";
  for (;;) {
    const { value, done } = await reader.read();
    if (value) buffer += decoder.decode(value, { stream: true });
    let cut = buffer.indexOf("\n");
    while (cut >= 0) {
      const line = buffer.slice(0, cut).trim();
      buffer = buffer.slice(cut + 1);
      if (line) yield JSON.parse(line) as StreamEvent;
      cut = buffer.indexOf("\n");
    }
    if (done) break;
  }
  if (buffer.trim()) yield JSON.parse(buffer) as StreamEvent;
}

const KST_OFFSET_MS = 9 * 60 * 60 * 1000;
const CUTOFF_PATTERN = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})$/;

export function kstNow(now: Date = new Date()): string {
  const k = new Date(now.getTime() + KST_OFFSET_MS);
  const pad = (n: number) => String(n).padStart(2, "0");
  return `${k.getUTCFullYear()}-${pad(k.getUTCMonth() + 1)}-${pad(k.getUTCDate())} ${pad(k.getUTCHours())}:${pad(k.getUTCMinutes())}`;
}

// KST "YYYY-MM-DD HH:MM" → 순간. 형식이 틀리거나 없는 날짜면 null.
export function parseKst(text: string): Date | null {
  const m = CUTOFF_PATTERN.exec(text);
  if (!m) return null;
  const [y, mo, d, h, mi] = m.slice(1).map(Number);
  const moment = new Date(Date.UTC(y, mo - 1, d, h, mi) - KST_OFFSET_MS);
  return kstNow(moment) === text ? moment : null;
}

export function tickerList(text: string): string[] {
  const seen = new Set<string>();
  for (const part of text.split(",")) {
    const t = part.trim().toUpperCase();
    if (t) seen.add(t);
  }
  return [...seen];
}

// IF-01: 보내기 전에 브라우저에서 같은 검사를 한다. 막히면 요청을 보내지 않는다.
export function inputProblem(opts: {
  demo: boolean;
  selected: DemoQuestion | null;
  question: string;
  tickers: string[];
  cutoff: string;
}): string | null {
  const { demo, selected, question, tickers, cutoff } = opts;
  if (demo && (!selected || question.trim() !== selected.question)) {
    return "데모 모드에서는 아래 제안의 고정 질문 3개 가운데서 골라 보냅니다. 자유롭게 물으려면 Key를 넣고 실제 모드로 실행하세요";
  }
  const missing: string[] = [];
  if (!demo && tickers.length === 0) missing.push("종목");
  if (!cutoff.trim()) missing.push("기준 시각");
  if (!question.trim()) missing.push("질문");
  if (missing.length) return "빠진 입력: " + missing.join(", ");
  const moment = parseKst(cutoff.trim());
  if (!moment) {
    return `기준 시각 형식이 틀림: '${cutoff.trim()}'. KST로 YYYY-MM-DD HH:MM 형식(예: 2026-06-30 18:00)으로 넣어 주세요`;
  }
  if (moment.getTime() > Date.now()) {
    return `기준 시각이 지금보다 늦음: ${cutoff.trim()} KST. 지금(${kstNow()} KST) 이전으로 넣어 주세요`;
  }
  return null;
}

// 원문 안에서 인용 문장을 찾아 [앞, 인용, 뒤]로 나눈다. 못 찾으면 [전체].
export function splitCited(text: string, cited: string): string[] {
  const words = cited.trim().split(/\s+/).filter(Boolean).map((w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  if (!words.length) return [text];
  const m = new RegExp(words.join("\\s+")).exec(text);
  if (!m) return [text];
  return [text.slice(0, m.index), m[0], text.slice(m.index + m[0].length)];
}

export function shortSection(section: string | null): string {
  if (!section) return "";
  const m = /^item\s+\d+[a-c]?/i.exec(section);
  return m ? m[0] : section.slice(0, 24);
}
