const pages = {
  overview: "Overview",
  urls: "URL Explorer",
  batches: "Batch Management",
  crawlers: "Crawler Monitoring",
  verification: "Human Verification",
};

function escapeHtml(value) {
  if (value == null) return "";
  const element = document.createElement("span");
  element.textContent = String(value);
  return element.innerHTML;
}

async function api(path, options) {
  const response = await fetch(path, options);
  if (!response.ok) throw new Error(`HTTP ${response.status}`);
  return response.json();
}

async function loadHealth() {
  const status = document.querySelector("#api-status");
  try {
    await api("/health");
    status.textContent = "API terhubung";
    status.className = "status status-ok";
  } catch {
    status.textContent = "API tidak terhubung";
    status.className = "status status-error";
  }
}

async function loadStats() {
  const stats = await api("/api/v1/dashboard/stats");
  const labels = [
    ["total_urls", "Total URL"],
    ["pending_urls", "URL Pending"],
    ["duplicate_attempts", "Duplikasi"],
    ["invalid_urls", "URL Invalid"],
    ["total_batches", "Total Batch"],
    ["crawler_instances", "Crawler Aktif"],
    ["pending_verification", "Menunggu Verifikasi"],
    ["verified_findings", "Temuan Terverifikasi"],
    ["rejected_findings", "Temuan Ditolak"],
  ];
  document.querySelector("#stats").innerHTML = labels.map(([key, label]) => `
    <article class="stat-card">
      <span>${escapeHtml(label)}</span>
      <strong>${escapeHtml(stats[key] ?? 0)}</strong>
    </article>
  `).join("");
}

async function loadUrls() {
  const params = new URLSearchParams({ page_size: "100" });
  const search = document.querySelector("#url-search").value.trim();
  const crawler = document.querySelector("#crawler-filter").value.trim();
  const status = document.querySelector("#status-filter").value;
  if (search) params.set("search", search);
  if (crawler) params.set("crawler_id", crawler);
  if (status) params.set("status", status);
  const data = await api(`/api/v1/urls?${params}`);
  document.querySelector("#url-table").innerHTML = data.items.map(item => `
    <tr>
      <td><a href="${escapeHtml(item.original_url)}" target="_blank" rel="noopener noreferrer">${escapeHtml(item.original_url)}</a></td>
      <td>${escapeHtml(item.domain)}</td>
      <td>${escapeHtml(item.crawler_id)}</td>
      <td>${escapeHtml(item.category_hint)}</td>
      <td>${escapeHtml(item.status)}</td>
      <td>${escapeHtml(item.discovered_at)}</td>
    </tr>
  `).join("") || `<tr><td colspan="6">Belum ada data URL.</td></tr>`;
}

async function loadBatches() {
  const batches = await api("/api/v1/batches");
  document.querySelector("#batch-table").innerHTML = batches.map(batch => `
    <tr>
      <td>#${escapeHtml(batch.batch_number)}</td>
      <td>${escapeHtml(batch.status)}</td>
      <td>${escapeHtml(batch.total_urls)}</td>
      <td>${escapeHtml(batch.created_at)}</td>
      <td>${escapeHtml(batch.export_path || "-")}</td>
      <td><button class="primary batch-export" data-batch-id="${escapeHtml(batch.id)}">Export CSV</button></td>
    </tr>
  `).join("") || `<tr><td colspan="5">Belum ada batch.</td></tr>`;
}

async function loadCrawlers() {
  const crawlers = await api("/api/v1/crawlers");
  document.querySelector("#crawler-table").innerHTML = crawlers.map(crawler => `
    <tr>
      <td>${escapeHtml(crawler.crawler_name)}</td>
      <td>${escapeHtml(crawler.member_identifier)}</td>
      <td>${escapeHtml(crawler.status)}</td>
      <td>${escapeHtml(crawler.duplicate_count ?? 0)}</td>
      <td>${escapeHtml(crawler.invalid_url_count ?? 0)}</td>
      <td>${escapeHtml(crawler.last_seen_at)}</td>
    </tr>
  `).join("") || `<tr><td colspan="4">Belum ada crawler terdaftar.</td></tr>`;
}

async function loadVerification() {
  const records = await api("/api/v1/verification");
  document.querySelector("#verification-table").innerHTML = records.map(record => `
    <tr>
      <td>${escapeHtml(record.collected_url_id)}</td>
      <td>${escapeHtml(record.verification_status)}</td>
      <td>${escapeHtml(record.category || "-")}</td>
      <td>${escapeHtml(record.reviewer || "-")}</td>
      <td>${escapeHtml(record.evidence_summary || "-")}</td>
    </tr>
  `).join("") || `<tr><td colspan="5">Belum ada hasil verifikasi.</td></tr>`;
}

document.querySelectorAll(".nav-item").forEach(button => {
  button.addEventListener("click", async () => {
    document.querySelectorAll(".nav-item").forEach(item => item.classList.remove("active"));
    button.classList.add("active");
    const page = button.dataset.page;
    document.querySelectorAll(".page").forEach(section => section.classList.add("hidden"));
    document.querySelector(`#${page}-page`).classList.remove("hidden");
    document.querySelector("#page-title").textContent = pages[page];
    if (page === "urls") await loadUrls();
    if (page === "batches") await loadBatches();
    if (page === "crawlers") await loadCrawlers();
    if (page === "verification") await loadVerification();
  });
});

document.querySelector("#url-refresh").addEventListener("click", loadUrls);
document.querySelector("#url-search").addEventListener("keydown", event => {
  if (event.key === "Enter") loadUrls();
});
document.querySelector("#process-batches").addEventListener("click", async () => {
  const result = await api("/api/v1/batches/process", {
    method: "POST",
  }).catch(() => null);
  if (result) {
    await loadBatches();
  }
});

document.querySelector("#batch-table").addEventListener("click", async event => {
  const button = event.target.closest(".batch-export");
  if (!button) return;
  const result = await api(`/api/v1/batches/${button.dataset.batchId}/export`, {
    method: "POST",
  }).catch(() => null);
  if (result) await loadBatches();
});

document.querySelector("#verification-form").addEventListener("submit", async event => {
  event.preventDefault();
  const urlId = document.querySelector("#verification-url-id").value;
  await api(`/api/v1/urls/${urlId}/verification`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      verification_status: document.querySelector("#verification-status").value,
      category: document.querySelector("#verification-category").value || null,
      reviewer: document.querySelector("#verification-reviewer").value || null,
      evidence_summary: document.querySelector("#verification-evidence").value || null,
    }),
  }).catch(() => null);
  await loadVerification();
});

loadHealth();
loadStats().catch(() => {
  document.querySelector("#stats").innerHTML = `<article class="stat-card"><span>Database</span><strong>Belum tersedia</strong></article>`;
});
