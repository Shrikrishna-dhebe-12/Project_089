
const API_BASE_URL = "http://127.0.0.1:8000/api/v1";

const jobsList = document.querySelector("#jobs-list");
const searchInput = document.querySelector("#search-input");
const scanButton = document.querySelector("#scan-button");
const statusMessage = document.querySelector("#status-message");

let allJobs = [];

async function apiRequest(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...options.headers },
    ...options,
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed (${response.status})`);
  }

  return response.status === 204 ? null : response.json();
}

function setStatus(message) {
  statusMessage.textContent = message;
}

function formatScore(score) {
  if (score === null || score === undefined) return "Not scored";
  return `${score}/10 match`;
}

function renderJobs(jobs) {
  if (!jobs.length) {
    jobsList.innerHTML = '<p class="empty-state">No matching jobs found.</p>';
    return;
  }

  jobsList.innerHTML = jobs.map((job) => {
    const title = escapeHtml(job.title || "Untitled role");
    const company = escapeHtml(job.company || "Company not listed");
    const location = escapeHtml(job.location || "Location not listed");
    const description = escapeHtml(job.match_reason || job.description || "");
    const score = formatScore(job.match_score);
    const url = safeUrl(job.url);

    return `
      <article class="job-card">
        <div>
          <h3>${title}</h3>
          <p class="job-meta">${company} · ${location}</p>
          ${description ? `<p class="job-description">${description}</p>` : ""}
        </div>
        <div class="job-side">
          <span class="score">${score}</span>
          ${url ? `<a class="job-link" href="${url}" target="_blank" rel="noopener noreferrer">View job ↗</a>` : ""}
        </div>
      </article>
    `;
  }).join("");
}

function escapeHtml(value) {
  return String(value).replace(/[&<>"']/g, (char) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#039;",
  })[char]);
}

function safeUrl(value) {
  try {
    const url = new URL(value);
    return ["https:", "http:"].includes(url.protocol) ? escapeHtml(url.href) : "";
  } catch {
    return "";
  }
}

async function loadJobs() {
  try {
    setStatus("");
    const data = await apiRequest("/jobs");
    allJobs = Array.isArray(data) ? data : (data.items || data.jobs || []);
    renderJobs(allJobs);
  } catch (error) {
    jobsList.innerHTML =
      '<p class="empty-state">Could not load jobs. Check that the backend is running.</p>';
    setStatus(error.message);
  }
}

async function loadStats() {
  try {
    const stats = await apiRequest("/stats");
    document.querySelector("#total-jobs").textContent =
      stats.total_jobs ?? stats.total ?? "—";
    document.querySelector("#strong-matches").textContent =
      stats.strong_matches ?? stats.high_matches ?? "—";
    document.querySelector("#jobs-today").textContent =
      stats.jobs_today ?? stats.added_today ?? "—";
  } catch {
    
  }
}

searchInput.addEventListener("input", () => {
  const query = searchInput.value.trim().toLowerCase();
  const filtered = allJobs.filter((job) =>
    `${job.title || ""} ${job.company || ""} ${job.location || ""}`
      .toLowerCase()
      .includes(query)
  );
  renderJobs(filtered);
});

scanButton.addEventListener("click", async () => {
  scanButton.disabled = true;
  setStatus("Starting job scan…");

  try {
    await apiRequest("/webhook/trigger-scan", { method: "POST" });
    setStatus("Scan started. Refreshing jobs…");
    await Promise.all([loadJobs(), loadStats()]);
  } catch (error) {
    setStatus(`Could not start scan: ${error.message}`);
  } finally {
    scanButton.disabled = false;
  }
});

Promise.all([loadJobs(), loadStats()]);