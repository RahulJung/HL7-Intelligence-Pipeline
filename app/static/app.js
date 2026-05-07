const sampleMessage = `MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|WEB${Date.now()}|P|2.5\rPID|1||PAT12345||SYNTHETIC^PATIENT||19800101|M\rPV1|1|E|ER||||1234^SYNTHETIC_PHYSICIAN\rOBX|1|ST|SYMPTOM||FEVER`;

const messageInput = document.querySelector("#message-input");
const resultBox = document.querySelector("#result-box");
const submitButton = document.querySelector("#submit-message");
const resetButton = document.querySelector("#reset-message");

messageInput.value = sampleMessage;

const formatNumber = (value) => new Intl.NumberFormat().format(value ?? 0);

async function fetchJson(path, options = {}) {
  const response = await fetch(path, options);
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}`);
  }
  return response.json();
}

function setMetric(id, value) {
  document.querySelector(`#${id}`).textContent = value;
}

function renderBars(containerId, values) {
  const container = document.querySelector(`#${containerId}`);
  const entries = Object.entries(values || {});
  const max = Math.max(...entries.map(([, count]) => count), 1);
  if (entries.length === 0) {
    container.innerHTML = "<p class=\"empty\">No data yet.</p>";
    return;
  }
  container.innerHTML = entries
    .map(([label, count]) => {
      const width = Math.max((count / max) * 100, 4);
      return `
        <div class="bar-row">
          <span>${label}</span>
          <div class="bar-track"><div class="bar-fill" style="width:${width}%"></div></div>
          <strong>${count}</strong>
        </div>
      `;
    })
    .join("");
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
          <td>${message.message_control_id}</td>
          <td>${message.message_type}</td>
          <td>${message.sending_facility}</td>
          <td>${message.encounter_class}</td>
          <td><span class="status">${message.processing_status}</span></td>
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
          <td>${failure.error_reason}</td>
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
          <td><span class="risk ${levelClass}">${signal.risk_score}</span></td>
          <td>${signal.symptom}</td>
          <td>${signal.facility}</td>
          <td>${signal.date}</td>
          <td>${signal.z_score}</td>
          <td>${signal.signal_level}</td>
        </tr>
      `;
    })
    .join("");
  explanation.textContent = signals[0].explanation;
}

async function refreshDashboard() {
  const [summary, messages, failures, signals] = await Promise.all([
    fetchJson("/api/metrics/summary"),
    fetchJson("/api/messages?limit=8"),
    fetchJson("/api/messages/errors?limit=5"),
    fetchJson("/api/ml/signals?limit=8"),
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
    await refreshDashboard();
  } catch (error) {
    resultBox.textContent = `Request failed: ${error.message}`;
  } finally {
    submitButton.disabled = false;
  }
});

resetButton.addEventListener("click", () => {
  messageInput.value = `MSH|^~\\&|SYNTHETIC_HOSPITAL|FACILITY_A|PUBLIC_HEALTH_APP|RECEIVER|202605061200||ADT^A01|WEB${Date.now()}|P|2.5\rPID|1||PAT12345||SYNTHETIC^PATIENT||19800101|M\rPV1|1|E|ER||||1234^SYNTHETIC_PHYSICIAN\rOBX|1|ST|SYMPTOM||FEVER`;
  resultBox.textContent = "Ready.";
});

refreshDashboard().catch((error) => {
  resultBox.textContent = `Unable to load dashboard data: ${error.message}`;
});
