(() => {
  const $ = (sel) => document.querySelector(sel);
  const demo = document.body.dataset.mode === "demo";
  let questions = [];

  const esc = (text) => String(text ?? "").replace(/[&<>"']/g, (c) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[c]);

  async function call(method, url, body) {
    const response = await fetch(url, {
      method,
      headers: body ? { "Content-Type": "application/json" } : {},
      body: body ? JSON.stringify(body) : undefined,
    });
    let data = null;
    try { data = await response.json(); } catch (_) { data = { error: `응답을 읽지 못함 (HTTP ${response.status})` }; }
    return { ok: response.ok, status: response.status, data };
  }

  function busy(on) {
    $("#busy").hidden = !on;
    $("#run").disabled = on;
    $("#compare").disabled = on;
  }

  function showError(message) {
    const box = $("#form-error");
    box.textContent = message || "";
    box.hidden = !message;
  }

  function currentQuestion() {
    return questions.find((q) => q.id === $("#demo-question").value);
  }

  function fillCutoffs() {
    const q = currentQuestion();
    if (!q) return;
    $("#demo-tickers").textContent = q.tickers.join(", ");
    const select = $("#cutoff-select");
    select.innerHTML = q.cutoffs.map((c) => `<option value="${esc(c)}">${esc(c)} KST</option>`).join("");
    select.value = q.cutoffs[q.cutoffs.length - 1];
  }

  async function loadDemoQuestions() {
    const { data } = await call("GET", "/api/demo/questions");
    questions = Array.isArray(data) ? data : [];
    const select = $("#demo-question");
    if (!questions.length) {
      select.innerHTML = "<option>데모 스냅샷이 아직 없음</option>";
      return;
    }
    select.innerHTML = questions.map((q) => `<option value="${esc(q.id)}">${esc(q.question)}</option>`).join("");
    select.addEventListener("change", fillCutoffs);
    fillCutoffs();
  }

  function request() {
    if (demo) {
      const q = currentQuestion();
      return q
        ? { tickers: q.tickers, cutoff: $("#cutoff-select").value, question: q.question, question_id: q.id }
        : { tickers: [], cutoff: "", question: "" };
    }
    return {
      tickers: $("#tickers").value.split(",").map((t) => t.trim()).filter(Boolean),
      cutoff: $("#cutoff").value.trim(),
      question: $("#question").value.trim(),
    };
  }

  function verifierLine(v) {
    if (!v) return "";
    const parts = [
      `원문에 없거나 기준 시각 뒤 문서를 가리킨 인용 <b>${v.removed_citations}</b>개 지움`,
      `계산 기록과 맞지 않는 수치 <b>${v.replaced_numbers}</b>개 바꿈`,
      `확인이 필요한 사실 주장 <b>${v.unverified_facts}</b>개`,
    ];
    return "검사기: " + parts.join(", ");
  }

  function renderClaims(analysis) {
    $("#answer").hidden = false;
    $("#answer-title").textContent = "답";
    $("#answer-meta").textContent =
      `기준 시각 ${analysis.cutoff_kst} KST, 검색한 공시 ${analysis.documents_searched}건, 모델 ${analysis.model}` +
      (analysis.recorded_cutoff_kst ? ` (녹화 기준 시각 ${analysis.recorded_cutoff_kst} KST)` : "");
    $("#verifier").innerHTML = verifierLine(analysis.verifier);
    $("#claims").innerHTML = analysis.claims.map((claim) => {
      const flag = claim.status === "확인필요" ? '<span class="claim-flag">확인 필요</span>' : "";
      const cites = claim.citations.map((c) =>
        `<button type="button" class="citation" aria-pressed="false" data-passage="${esc(c.passage_id)}"` +
        ` data-cited="${esc(c.cited_text)}" title="${esc(c.cited_text)}">${esc(c.title)}${c.section ? " · " + esc(shortSection(c.section)) : ""}</button>`
      ).join("");
      return `<li class="claim"><span class="kind kind-${esc(claim.kind)}">${esc(claim.kind)}</span>` +
        `<div><p class="claim-text">${esc(claim.text)}${flag}</p>` +
        (cites ? `<div class="citations">${cites}</div>` : "") + "</div></li>";
    }).join("");
  }

  function shortSection(section) {
    const m = section.match(/^item\s+\d+[a-c]?/i);
    return m ? m[0] : section.slice(0, 24);
  }

  function renderNoEvidence(body) {
    $("#answer").hidden = false;
    $("#answer-title").textContent = "근거를 찾지 못함";
    $("#answer-meta").textContent = `기준 시각 ${body.cutoff_kst} KST 이전 공시 ${body.documents_searched}건을 검색했지만 관련 구간이 없어 답을 만들지 않았습니다.`;
    $("#verifier").textContent = "";
    $("#claims").innerHTML = "";
  }

  function highlight(text, cited) {
    const safe = esc(text);
    const words = String(cited || "").trim().split(/\s+/).filter(Boolean).map((w) =>
      esc(w).replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
    if (!words.length) return safe;
    const pattern = new RegExp(words.join("\\s+"));
    return safe.replace(pattern, (m) => `<mark>${m}</mark>`);
  }

  async function openPassage(button) {
    document.querySelectorAll(".citation[aria-pressed='true']").forEach((b) => b.setAttribute("aria-pressed", "false"));
    button.setAttribute("aria-pressed", "true");
    const { ok, data } = await call("GET", `/api/passages/${encodeURIComponent(button.dataset.passage)}`);
    if (!ok) { showError(data.error); return; }
    const panel = $("#passage-panel");
    panel.querySelector(".passage-title").textContent = data.title;
    panel.querySelector(".passage-time").textContent = `공개 시각 ${data.available_at_kst} (문서 ${data.accession})`;
    panel.querySelector(".passage-section").textContent = data.section || "";
    panel.querySelector(".passage-text").innerHTML = highlight(data.text, button.dataset.cited);
    const link = panel.querySelector("a.passage-link");
    link.href = data.source_url;
    panel.hidden = false;
    $("#source-empty").hidden = true;
    const mark = panel.querySelector("mark");
    if (mark) mark.scrollIntoView({ block: "center" });
  }

  function renderComparison(body) {
    $("#comparison").hidden = false;
    $("#comparison-meta").textContent = `기준 시각 ${body.cutoff_kst} KST 이전에 접수된 XBRL 값만 씀`;
    let lastGroup = "";
    const rows = [];
    for (const c of body.calcs) {
      const group = `${c.company} ${c.view}`;
      if (group !== lastGroup) {
        rows.push(`<tr class="group"><td colspan="8">${esc(c.company)} · ${esc(c.view)}</td></tr>`);
        lastGroup = group;
      }
      const held = c.status !== "계산됨";
      const source = c.inputs.map((i) => `${i.tag} ${i.accn}`).join("<br>");
      rows.push(
        `<tr><td>${esc(c.company)}</td><td>${esc(c.view)}</td><td>${esc(c.metric)}</td><td>${esc(c.period)}</td>` +
        `<td class="num">${held ? "—" : esc(c.display)}</td>` +
        `<td class="${held ? "held" : ""}">${held ? "보류: " + esc(c.reason) : "계산됨"}</td>` +
        `<td>${esc(c.formula)}</td><td class="src">${source}</td></tr>`);
    }
    $("#calc-table tbody").innerHTML = rows.join("") || '<tr><td colspan="8">계산할 수치가 없음</td></tr>';
  }

  async function loadFilings() {
    const { data: companies } = await call("GET", "/api/companies");
    if (!Array.isArray(companies) || !companies.length) {
      $("#filings-body").innerHTML = "<p class=\"meta\">아직 등록된 기업이 없음</p>";
      return;
    }
    const parts = [];
    for (const company of companies) {
      const { data: docs } = await call("GET", `/api/companies/${company.cik}/documents`);
      parts.push(`<h3>${esc(company.ticker)} ${esc(company.name)}</h3><table><thead><tr><th>양식</th><th>보고 기간</th>` +
        `<th>공개 시각</th><th>상태</th><th class="num">구간</th></tr></thead><tbody>` +
        docs.map((d) => `<tr><td><a href="${esc(d.source_url)}" target="_blank" rel="noopener noreferrer">${esc(d.form)}</a></td>` +
          `<td>${esc(d.report_date)}</td><td>${esc(d.available_at_kst)}</td>` +
          `<td class="${d.status === "등록됨" ? "" : "doc-failed"}">${esc(d.status)}${d.fail_reason ? ": " + esc(d.fail_reason) : ""}</td>` +
          `<td class="num">${d.passage_count}</td></tr>`).join("") + "</tbody></table>");
    }
    $("#filings-body").innerHTML = parts.join("");
  }

  $("#ask").addEventListener("submit", async (event) => {
    event.preventDefault();
    showError("");
    busy(true);
    try {
      const { ok, data } = await call("POST", "/api/analyses", request());
      if (!ok) { showError(data.error || "분석 실패"); return; }
      if (data.status === "no_evidence") renderNoEvidence(data); else renderClaims(data);
      loadFilings();
    } finally {
      busy(false);
    }
  });

  $("#compare").addEventListener("click", async () => {
    showError("");
    const body = request();
    busy(true);
    try {
      const { ok, data } = await call("POST", "/api/comparisons", { tickers: body.tickers, cutoff: body.cutoff });
      if (!ok) { showError(data.error || "비교 실패"); return; }
      renderComparison(data);
    } finally {
      busy(false);
    }
  });

  $("#claims").addEventListener("click", (event) => {
    const button = event.target.closest(".citation");
    if (button) openPassage(button);
  });

  $("#close-panel").addEventListener("click", () => {
    $("#passage-panel").hidden = true;
    $("#source-empty").hidden = false;
  });

  $("#filings").addEventListener("toggle", () => { if ($("#filings").open) loadFilings(); });

  if (demo) loadDemoQuestions();
})();
