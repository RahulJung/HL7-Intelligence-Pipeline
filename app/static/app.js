const sampleMessage = () => `MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202612191200||ADT^A01|WEB${Date.now()}|P|2.5\rPID|1||PAT12345||SYNTHETIC^PATIENT||19800101|M\rPV1|1|E|ER||||1234^SYNTHETIC_PHYSICIAN\rOBX|1|ST|SYMPTOM||FEVER`;

const messageInput = document.querySelector("#message-input");
const resultBox = document.querySelector("#result-box");
const submitButton = document.querySelector("#submit-message");
const resetButton = document.querySelector("#reset-message");

let currentSample = sampleMessage();
messageInput.value = currentSample;

const formatNumber = (value) => new Intl.NumberFormat().format(value ?? 0);

async function fetchJson(path, options = {}) {
  const response = await fetch(path, options);
  if (!response.ok) {
    if (response.status === 429) throw new Error("Too many submissions. Wait a few seconds and try again.");
    if (response.status === 413) throw new Error("The public demo accepts messages up to 16 KiB.");
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json();
}

function setMetric(id, value) {
  document.querySelector(`#${id}`).textContent = value;
}

const plotStyle = {
  font: { family: "system-ui, sans-serif", color: "#15584b" },
  margin: { t: 16, b: 50, l: 52, r: 22 },
  yaxis: { rangemode: "tozero", gridcolor: "#edf2f0", fixedrange: true },
};
const plotOptions = { responsive: true, displaylogo: false, displayModeBar: false };

function renderBars(id, values) {
  const node = document.getElementById(id);
  const labels = Object.keys(values);
  if (!labels.length || !window.Plotly) {
    node.textContent = labels.map(k => k + " · " + values[k]).join(" / ") || "No data yet.";
    return;
  }
  Plotly.react(node, [{
    type: "bar", x: labels.map(escaped), y: Object.values(values), marker: { color: "#1f7a68" },
    text: Object.values(values).map(formatNumber), textposition: "auto",
    hovertemplate: "%{x} · %{y} messages<extra></extra>",
  }], { ...plotStyle, height: 215, xaxis: { automargin: true, fixedrange: true } }, plotOptions);
}

const facilityFilter = document.querySelector("#facility-filter");
const flaggedOnly = document.querySelector("#flagged-only");
let dailyRows = [];

function renderTrends() {
  const rows = dailyRows.filter(row => !facilityFilter.value || row.facility === facilityFilter.value);
  const totals = new Map();
  const flags = new Set();
  let count = 0;
  for (const row of rows) {
    totals.set(row.date, (totals.get(row.date) || 0) + row.message_count);
    if (row.anomaly_flag) flags.add(row.date);
    count += row.message_count;
  }
  const dates = [...totals.keys()].sort();
  const plural = (n, unit) => formatNumber(n) + " " + unit + (n === 1 ? "" : "s");
  setMetric("volume-summary", [
    plural(count, "message"), plural(dates.length, "observed day"), plural(flags.size, "flagged day"),
  ].join(" · "));
  const chart = document.querySelector("#volume-chart");
  if (dates.length && window.Plotly) {
    Plotly.react(chart, [{
      type: "scatter", mode: "lines+markers", x: dates, y: dates.map(date => totals.get(date)),
      line: { color: "#1f7a68", width: 3 }, fill: "tozeroy", fillcolor: "rgba(31,122,104,.08)",
      marker: { size: dates.map(date => flags.has(date) ? 11 : 6),
        color: dates.map(date => flags.has(date) ? "#b83a4b" : "#1f7a68") },
      text: dates.map(date => flags.has(date) ? " · Flagged facility" : ""),
      hovertemplate: "%{x|%b %d, %Y}<br>%{y} messages%{text}<extra></extra>",
    }], { ...plotStyle, height: 280, xaxis: { type: "date", tickformat: "%b %d", fixedrange: true } }, plotOptions);
  } else {
    chart.textContent = dates.length ? "Chart unavailable. View daily counts in the table." : "No dated messages yet.";
  }
  const body = document.querySelector("#anomaly-body");
  body.replaceChildren();
  for (const row of rows) {
    if (flaggedOnly.checked && !row.anomaly_flag) continue;
    const tr = body.insertRow();
    for (const value of [row.date, row.facility, row.message_count, row.baseline_average, row.z_score]) {
      tr.insertCell().textContent = value;
    }
    const status = document.createElement("span");
    status.className = row.anomaly_flag ? "status failed" : "status";
    status.textContent = row.anomaly_flag ? "Flagged" : "Typical";
    tr.insertCell().append(status);
  }
  if (!body.rows.length) {
    const cell = body.insertRow().insertCell();
    cell.colSpan = 6;
    cell.textContent = rows.length ? "No flags for this selection." : "No observations yet.";
  }
}

facilityFilter.addEventListener("change", renderTrends);
flaggedOnly.addEventListener("change", renderTrends);

function escaped(value) {
  const span = document.createElement("span");
  span.textContent = value ?? "";
  return span.innerHTML;
}

function renderMessages(messages) {
  const body = document.querySelector("#messages-body");
  if (!messages.length) {
    body.innerHTML = "<tr><td colspan=\"5\">No processed messages yet.</td></tr>";
    return;
  }
  body.innerHTML = messages
    .map(
      (message) => `
        <tr>
          <td>${escaped(message.message_control_id)}</td>
          <td>${escaped(message.message_type)}</td>
          <td>${escaped(message.sending_facility)}</td>
          <td>${escaped(message.encounter_class)}</td>
          <td><span class="status">${escaped(message.processing_status)}</span></td>
        </tr>
      `,
    )
    .join("");
}

function renderFailures(failures) {
  const body = document.querySelector("#failures-body");
  if (!failures.length) {
    body.innerHTML = "<tr><td colspan=\"3\">No failed messages yet.</td></tr>";
    return;
  }
  body.innerHTML = failures
    .map(
      (failure) => `
        <tr>
          <td><span class="status failed">FAILED</span></td>
          <td>${escaped(failure.error_reason)}</td>
          <td>${new Date(failure.created_at).toLocaleString()}</td>
        </tr>
      `,
    )
    .join("");
}

function renderSignals(signals) {
  const body = document.querySelector("#signals-body");
  const explanation = document.querySelector("#signal-explanation");
  if (!signals.length) {
    body.innerHTML = "<tr><td colspan=\"6\">No symptom signals yet.</td></tr>";
    explanation.textContent = "Process messages with OBX symptom observations to generate signals.";
    return;
  }
  body.innerHTML = signals
    .map((signal) => {
      const levelClass = signal.signal_level.toLowerCase();
      return `
        <tr>
          <td><span class="risk ${levelClass}">${escaped(signal.risk_score)}</span></td>
          <td>${escaped(signal.symptom)}</td>
          <td>${escaped(signal.facility)}</td>
          <td>${escaped(signal.date)}</td>
          <td>${escaped(signal.z_score)}</td>
          <td>${escaped(signal.signal_level)}</td>
        </tr>
      `;
    })
    .join("");
  explanation.textContent = signals[0].explanation;
}

async function refreshDashboard() {
  const [summary, messages, failures, signals, anomalies] = await Promise.all([
    fetchJson("/api/metrics/summary"),
    fetchJson("/api/messages?limit=8"),
    fetchJson("/api/messages/errors?limit=50"),
    fetchJson("/api/ml/signals?limit=50"),
    fetchJson("/api/anomalies"),
  ]);

  setMetric("metric-total", formatNumber(summary.total_messages));
  setMetric("metric-success", formatNumber(summary.successful_messages));
  setMetric("metric-failed", formatNumber(summary.failed_messages));
  setMetric("metric-rate", `${summary.success_rate}%`);
  setMetric("metric-latency", `${summary.average_processing_time_ms} ms`);
  renderBars("facility-bars", summary.messages_by_facility);
  renderBars("type-bars", summary.messages_by_type);
  renderMessages(messages);
  renderFailures(failures);
  renderSignals(signals);
  dailyRows = anomalies.sort((a, b) => b.date.localeCompare(a.date));
  const selected = facilityFilter.value;
  facilityFilter.replaceChildren(new Option("All facilities", ""));
  for (const name of [...new Set(dailyRows.map(row => row.facility))].sort()) {
    facilityFilter.add(new Option(name, name, false, name === selected));
  }
  renderTrends();
}

submitButton.addEventListener("click", async () => {
  submitButton.disabled = true;
  resultBox.textContent = "Processing message...";
  try {
    const response = await fetchJson("/api/hl7/process", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: messageInput.value }),
    });
    resultBox.textContent = JSON.stringify(response, null, 2);
    if (response.status === "SUCCESS" && messageInput.value === currentSample.replaceAll("\r", "\n")) {
      currentSample = sampleMessage();
      messageInput.value = currentSample;
    }
    await refreshDashboard();
  } catch (error) {
    resultBox.textContent = `Request failed: ${error.message}`;
  } finally {
    submitButton.disabled = false;
  }
});

resetButton.addEventListener("click", () => {
  currentSample = sampleMessage();
  messageInput.value = currentSample;
  resultBox.textContent = "Ready.";
});

refreshDashboard().catch((error) => {
  resultBox.textContent = `Unable to load dashboard data: ${error.message}`;
});
