const PRESETS = {
  invoice:
    "Tax Invoice #INV-4092 from CloudScale Solutions Pvt Ltd. Billing period November 2026. Subtotal $1,450.00 plus 18% GST. Remittance via NEFT within 15 days. Purchase order PO-7821.",
  resume:
    "Abhishek Siddanna Badiger | B.Tech Computer Science, Garden City University. Skills: Python, scikit-learn, NLTK, pandas, NumPy, TF-IDF text classification, model evaluation, and Flask APIs.",
  legal:
    "Mutual Non-Disclosure Agreement: The receiving party agrees to maintain strict confidentiality of proprietary technical specifications. Governed by the laws of Karnataka with arbitration in Bengaluru.",
  support:
    "Helpdesk Ticket #9921: User cannot download monthly billing PDF from the portal and receives HTTP 500 timeout after password reset. Urgent engineering investigation requested.",
  report:
    "Monthly AI Operations Review: Compared Multinomial Naive Bayes, Logistic Regression, Linear SVM, and Random Forest using 75/25 stratified split. Bigram TF-IDF reduced confusion on legal clauses.",
};

let lastCompareData = null;

function $(id) {
  return document.getElementById(id);
}

function renderPredictionResult(data) {
  $("predCategory").textContent = data.prediction;
  $("predConfidence").textContent = `${(data.confidence * 100).toFixed(1)}%`;

  $("scoreBars").innerHTML = Object.entries(data.scores)
    .map(([cls, score]) => {
      const pct = Math.max(0, Math.min(100, score * 100));
      return `
        <div class="bar-row">
          <strong>${cls}</strong>
          <div class="bar-track"><div class="bar-fill" style="width:${pct.toFixed(1)}%"></div></div>
          <span>${pct.toFixed(1)}%</span>
        </div>`;
    })
    .join("");

  $("topTermsOut").innerHTML = (data.top_terms || [])
    .slice(0, 8)
    .map((item) => `<span class="term-pill">${item.term}</span>`)
    .join("");
}

async function runPredict() {
  const text = $("docInput").value.trim();
  if (!text) return;

  const btn = $("btnPredict");
  btn.disabled = true;
  btn.textContent = "Classifying...";
  try {
    const res = await fetch("/api/predict", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text,
        model: $("predictModel").value,
        vectorizer: "tfidf",
        max_ngram: 1,
        dataset_mode: $("datasetMode").value,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Prediction failed");
    renderPredictionResult(data);
  } catch (err) {
    $("predCategory").textContent = "Error";
    $("predConfidence").textContent = "—";
  } finally {
    btn.disabled = false;
    btn.textContent = "Classify Text";
  }
}

function renderConfusionMatrix(modelResult) {
  const labels = modelResult.labels || [];
  const cm = modelResult.confusion_matrix || [];
  let html = `<table class="cm-table"><thead><tr><th>Actual \\ Pred</th>`;
  labels.forEach((l) => (html += `<th>${l}</th>`));
  html += `</tr></thead><tbody>`;
  cm.forEach((row, i) => {
    html += `<tr><th>${labels[i]}</th>`;
    const rowSum = row.reduce((a, b) => a + b, 0) || 1;
    row.forEach((val, j) => {
      const alpha = Math.min(0.85, (val / rowSum) * 0.85);
      const bg =
        i === j
          ? `rgba(15, 118, 110, ${Math.max(0.08, alpha)})`
          : val > 0
          ? `rgba(220, 38, 38, ${Math.max(0.12, alpha)})`
          : "transparent";
      const fg = alpha > 0.5 ? "#fff" : "#0f172a";
      html += `<td style="background:${bg};color:${fg};font-weight:${i === j ? 700 : 400}">${val}</td>`;
    });
    html += `</tr>`;
  });
  html += `</tbody></table>`;
  $("confusionMatrixBox").innerHTML = html;
}

async function runCompare() {
  const res = await fetch("/api/compare", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      dataset_mode: $("datasetMode").value,
      vectorizer: "tfidf",
      max_ngram: 1,
    }),
  });
  const data = await res.json();
  if (!res.ok) return;

  lastCompareData = data;
  $("compareSubtitle").textContent = `${data.dataset_source} — Train/Test 75%/25% (Seed 42)`;

  $("compareTable").querySelector("tbody").innerHTML = data.results
    .map(
      (r) => `
      <tr>
        <td><strong>${r.model_name}</strong></td>
        <td>${(r.accuracy * 100).toFixed(1)}%</td>
        <td>${(r.precision * 100).toFixed(1)}%</td>
        <td>${(r.recall * 100).toFixed(1)}%</td>
        <td><strong>${(r.f1 * 100).toFixed(1)}%</strong></td>
      </tr>`
    )
    .join("");

  $("compareChart").innerHTML = data.results
    .map(
      (r) => `
      <div>
        <div class="chart-label">
          <span>${r.model_name}</span>
          <span>F1 ${(r.f1 * 100).toFixed(1)}%</span>
        </div>
        <div class="bar-track"><div class="bar-fill" style="width:${(r.f1 * 100).toFixed(1)}%"></div></div>
      </div>`
    )
    .join("");

  const cmSelect = $("cmModelSelect");
  cmSelect.innerHTML = data.results
    .map((r, idx) => `<option value="${idx}">${r.model_name}</option>`)
    .join("");
  cmSelect.onchange = () => renderConfusionMatrix(data.results[Number(cmSelect.value)]);
  renderConfusionMatrix(data.results[0]);
}

async function runTests() {
  const banner = $("testSummaryBanner");
  banner.textContent = "Running automated verification...";
  const res = await fetch("/api/tests", { method: "POST" });
  const data = await res.json();

  banner.className = `banner ${data.all_passed ? "ok" : "fail"}`;
  banner.textContent = data.all_passed
    ? `PASSED: ${data.passed}/${data.total} Automated Unit Tests + CLI Smoke Check`
    : `${data.passed}/${data.total} Unit Tests Passed`;

  $("testsTable").querySelector("tbody").innerHTML = (data.cases || [])
    .map(
      (c, i) => `
      <tr>
        <td>${i + 1}</td>
        <td><code>${c.name}</code></td>
        <td class="${c.status === "passed" ? "status-pass" : "status-fail"}">${c.status.toUpperCase()}</td>
      </tr>`
    )
    .join("");

  $("smokeTestOut").textContent = data.smoke_test_output || "";
}

async function runTuning() {
  const out = $("tuneOutput");
  out.textContent = "Running 3-fold GridSearchCV...";
  const res = await fetch("/api/tune", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ dataset_mode: $("datasetMode").value }),
  });
  const data = await res.json();
  if (!res.ok) {
    out.textContent = data.error || "Tuning failed";
    return;
  }
  out.innerHTML = `
    <div><strong>Best Params:</strong> C=${data.best_params.C}, ngram=(${data.best_params.ngram_range.join(",")})</div>
    <div><strong>3-Fold CV F1:</strong> ${(data.best_cv_f1 * 100).toFixed(1)}% &bull; <strong>Test Accuracy:</strong> ${(data.test_metrics.accuracy * 100).toFixed(1)}%</div>
  `;
}

// Event bindings
document.querySelectorAll(".chip[data-preset]").forEach((chip) => {
  chip.addEventListener("click", () => {
    document.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));
    chip.classList.add("active");
    $("uploadFileStatus").textContent = "";
    $("docInput").value = PRESETS[chip.dataset.preset] || "";
    runPredict();
  });
});

$("btnPredict").addEventListener("click", runPredict);
$("predictModel").addEventListener("change", runPredict);
$("btnRunTests").addEventListener("click", runTests);
$("btnTune").addEventListener("click", runTuning);

$("docUpload").addEventListener("change", async (e) => {
  const file = e.target.files[0];
  if (!file) return;
  document.querySelectorAll(".chip").forEach((c) => c.classList.remove("active"));

  if (file.name.toLowerCase().endsWith(".pdf")) {
    const statusEl = $("uploadFileStatus");
    statusEl.textContent = `Reading ${file.name}...`;
    const fd = new FormData();
    fd.append("file", file);
    fd.append("model", $("predictModel").value);
    fd.append("vectorizer", "tfidf");
    fd.append("max_ngram", "1");
    fd.append("dataset_mode", $("datasetMode").value);

    const res = await fetch("/api/predict", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) {
      statusEl.textContent = data.error || "Failed to read PDF";
      return;
    }
    $("docInput").value = data.extracted_text || "";
    statusEl.textContent = `Loaded PDF: ${file.name}`;
    renderPredictionResult(data);
  } else {
    $("uploadFileStatus").textContent = `Loaded file: ${file.name}`;
    $("docInput").value = await file.text();
    runPredict();
  }
  e.target.value = "";
});

$("datasetMode").addEventListener("change", async () => {
  await Promise.all([runPredict(), runCompare()]);
});

$("btnExportCsv").addEventListener("click", () => {
  if (!lastCompareData) return;
  const rows = [
    ["Algorithm", "Accuracy", "Precision", "Recall", "F1-Score"],
    ...lastCompareData.results.map((r) => [
      r.model_name,
      r.accuracy,
      r.precision,
      r.recall,
      r.f1,
    ]),
  ];
  const blob = new Blob([rows.map((r) => r.join(",")).join("\n")], { type: "text/csv" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = "model_comparison.csv";
  a.click();
});

// Auto-load sample document, prediction, 4-model comparison, and 8 unit tests on page open
async function bootstrapDemo() {
  $("docInput").value = PRESETS.invoice;
  await Promise.all([runPredict(), runCompare(), runTests()]);
  const pill = $("liveStatusPill");
  pill.className = "pill-ready";
  pill.textContent = "Demo Ready";
}

bootstrapDemo();
