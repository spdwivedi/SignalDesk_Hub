document.addEventListener("DOMContentLoaded", () => {
  const toArr = (d, k) => Array.isArray(d) ? d : (d && Array.isArray(d[k]) ? d[k] : (d && Array.isArray(d.items) ? d.items : []));

  async function fetchJSON(url, options = {}) {
    try {
      const res = await fetch(url, options);
      if (!res.ok) return null;
      return await res.json();
    } catch (e) {
      return null;
    }
  }

  async function updateKPIs() {
    const data = await fetchJSON("/api/summary");
    if (data) {
      const elOpen = document.getElementById("kpi-open-incidents");
      if (elOpen) elOpen.textContent = data.open_incidents ?? 0;

      const elSla = document.getElementById("kpi-sla-breaches");
      if (elSla) elSla.textContent = data.sla_breaches ?? 0;

      const elRb = document.getElementById("kpi-runbooks");
      if (elRb) elRb.textContent = data.runbooks ?? 0;

      const elAud = document.getElementById("kpi-audit-events");
      if (elAud) elAud.textContent = data.audit_events ?? 0;
    }
  }

  async function loadIncidents(query = "", severity = "") {
    let url = "/api/incidents";
    const params = [];
    if (query) params.push(`q=${encodeURIComponent(query)}`);
    if (severity && severity !== "All") params.push(`severity=${encodeURIComponent(severity)}`);
    if (params.length > 0) url += `?${params.join("&")}`;

    const data = await fetchJSON(url);
    const list = toArr(data);
    const container = document.getElementById("incident-list");
    if (container) {
      container.innerHTML = "";
      list.forEach(inc => {
        const div = document.createElement("div");
        div.className = "incident-item";
        div.innerHTML = `
          <span><strong>${inc.title || "Untitled"}</strong> (${inc.severity || "P2"} - ${inc.status || "open"})</span>
          <div>
            <button class="btn-ack-incident" data-id="${inc.id}">Ack</button>
            <button class="btn-resolve-incident" data-id="${inc.id}">Resolve</button>
            <button class="btn-escalate-incident" data-id="${inc.id}">Escalate</button>
          </div>
        `;
        container.appendChild(div);
      });

      container.querySelectorAll(".btn-ack-incident").forEach(btn => {
        btn.addEventListener("click", async () => {
          await fetchJSON(`/api/incidents/${btn.dataset.id}/ack`, { method: "PATCH" });
          loadIncidents();
          updateKPIs();
        });
      });
      container.querySelectorAll(".btn-resolve-incident").forEach(btn => {
        btn.addEventListener("click", async () => {
          await fetchJSON(`/api/incidents/${btn.dataset.id}/resolve`, { method: "PATCH" });
          loadIncidents();
          updateKPIs();
        });
      });
      container.querySelectorAll(".btn-escalate-incident").forEach(btn => {
        btn.addEventListener("click", async () => {
          await fetchJSON(`/api/incidents/${btn.dataset.id}/escalate`, { method: "PATCH" });
          loadIncidents();
          updateKPIs();
        });
      });
    }

    const svg = document.getElementById("sla-chart-svg");
    if (svg) {
      svg.innerHTML = "";
      list.forEach((inc, idx) => {
        const rect = document.createElementNS("http://www.w3.org/2000/svg", "rect");
        rect.setAttribute("x", String(idx * 60 + 20));
        rect.setAttribute("y", "40");
        rect.setAttribute("width", "40");
        rect.setAttribute("height", "120");
        rect.setAttribute("fill", inc.severity === "P1" ? "#e74c3c" : "#3498db");
        svg.appendChild(rect);
      });
    }
  }

  async function loadSlaRules() {
    const data = await fetchJSON("/api/sla/rules");
    const list = toArr(data);
    const container = document.getElementById("sla-rules-list");
    if (container) {
      container.innerHTML = "";
      list.forEach(r => {
        const div = document.createElement("div");
        div.className = "sla-rule-item";
        div.textContent = r.name || "SLA Rule";
        container.appendChild(div);
      });
    }
  }

  async function loadRunbooks() {
    const data = await fetchJSON("/api/runbooks");
    const list = toArr(data);
    const container = document.getElementById("runbook-list");
    if (container) {
      container.innerHTML = "";
      list.forEach(rb => {
        const div = document.createElement("div");
        div.className = "runbook-item";
        div.innerHTML = `<span>${rb.name || "Runbook"}</span> <button class="btn-exec-single" data-id="${rb.id}">Execute</button>`;
        container.appendChild(div);
      });
      container.querySelectorAll(".btn-exec-single").forEach(btn => {
        btn.addEventListener("click", async () => {
          const res = await fetchJSON(`/api/runbooks/${btn.dataset.id}/execute`, { method: "POST" });
          const banner = document.getElementById("runbook-status-banner");
          if (banner) banner.textContent = res ? (res.message || "Executed successfully") : "Execution failed";
          updateKPIs();
          loadAuditLogs();
        });
      });
    }
  }

  async function loadAuditLogs() {
    const data = await fetchJSON("/api/audit");
    const list = toArr(data);
    const container = document.getElementById("audit-log-list");
    if (container) {
      container.innerHTML = "";
      list.forEach(l => {
        const div = document.createElement("div");
        div.className = "audit-item";
        div.textContent = `[${l.timestamp || ""}] ${l.action || ""}: ${l.details || ""}`;
        container.appendChild(div);
      });
    }
  }

  // Tab switching logic
  const tabs = [
    { tab: "tab-incidents", pane: "pane-incidents" },
    { tab: "tab-sla", pane: "pane-sla" },
    { tab: "tab-runbooks", pane: "pane-runbooks" },
    { tab: "tab-audit", pane: "pane-audit" }
  ];

  tabs.forEach(t => {
    const btn = document.getElementById(t.tab);
    const pane = document.getElementById(t.pane);
    if (btn && pane) {
      btn.addEventListener("click", () => {
        tabs.forEach(other => {
          const p = document.getElementById(other.pane);
          if (p) p.style.display = "none";
        });
        pane.style.display = "block";
      });
    }
  });

  // Default active pane
  tabs.forEach((t, i) => {
    const pane = document.getElementById(t.pane);
    if (pane) {
      pane.style.display = i === 0 ? "block" : "none";
    }
  });

  // Modal handlers
  const btnNewInc = document.getElementById("btn-new-incident");
  const modalInc = document.getElementById("modal-new-incident");
  const btnCloseInc = document.getElementById("btn-close-inc-modal");
  const btnCreateInc = document.getElementById("btn-create-incident-confirm");

  if (btnNewInc && modalInc) {
    btnNewInc.addEventListener("click", () => {
      modalInc.classList.remove("hidden");
      modalInc.style.display = "flex";
    });
  }
  if (btnCloseInc && modalInc) {
    btnCloseInc.addEventListener("click", () => {
      modalInc.classList.add("hidden");
      modalInc.style.display = "none";
    });
  }
  if (btnCreateInc && modalInc) {
    btnCreateInc.addEventListener("click", async () => {
      const titleInput = document.getElementById("input-inc-title");
      const sevInput = document.getElementById("select-inc-severity");
      const payload = {
        title: titleInput ? titleInput.value : "New Incident",
        severity: sevInput ? sevInput.value : "P2"
      };
      await fetchJSON("/api/incidents", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      modalInc.classList.add("hidden");
      modalInc.style.display = "none";
      loadIncidents();
      updateKPIs();
      loadAuditLogs();
    });
  }

  // Filtering
  const btnApply = document.getElementById("btn-filter-apply");
  const btnClear = document.getElementById("btn-filter-clear");
  const searchInput = document.getElementById("input-incident-search");
  const severitySelect = document.getElementById("select-severity-filter");

  if (btnApply) {
    btnApply.addEventListener("click", () => {
      const q = searchInput ? searchInput.value : "";
      const sev = severitySelect ? severitySelect.value : "";
      loadIncidents(q, sev);
    });
  }
  if (btnClear) {
    btnClear.addEventListener("click", () => {
      if (searchInput) searchInput.value = "";
      if (severitySelect) severitySelect.value = "All";
      loadIncidents();
    });
  }

  // SLA rules actions
  const btnAddSla = document.getElementById("btn-add-sla-rule");
  if (btnAddSla) {
    btnAddSla.addEventListener("click", async () => {
      const nameInput = document.getElementById("input-rule-name");
      const payload = { name: nameInput ? nameInput.value : "New SLA Rule", priority: "P1" };
      await fetchJSON("/api/sla/rules", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      loadSlaRules();
      updateKPIs();
      loadAuditLogs();
    });
  }

  const btnEvalSla = document.getElementById("btn-eval-sla-rules");
  if (btnEvalSla) {
    btnEvalSla.addEventListener("click", async () => {
      await fetchJSON("/api/sla/evaluate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ priority: "P1" })
      });
      updateKPIs();
      loadAuditLogs();
    });
  }

  // Runbook actions
  const btnAddRb = document.getElementById("btn-add-runbook");
  if (btnAddRb) {
    btnAddRb.addEventListener("click", async () => {
      const nameInput = document.getElementById("input-runbook-name");
      const payload = { name: nameInput ? nameInput.value : "New Runbook", steps: [] };
      await fetchJSON("/api/runbooks", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      loadRunbooks();
      updateKPIs();
      loadAuditLogs();
    });
  }

  const btnExecRb = document.getElementById("btn-exec-runbook");
  if (btnExecRb) {
    btnExecRb.addEventListener("click", async () => {
      const data = await fetchJSON("/api/runbooks");
      const list = toArr(data);
      if (list.length > 0) {
        const firstId = list[0].id;
        const res = await fetchJSON(`/api/runbooks/${firstId}/execute`, { method: "POST" });
        const banner = document.getElementById("runbook-status-banner");
        if (banner) banner.textContent = res ? (res.message || "Executed successfully") : "Execution failed";
        updateKPIs();
        loadAuditLogs();
      }
    });
  }

  // Audit / Bundle actions
  const btnEmitAudit = document.getElementById("btn-emit-audit");
  if (btnEmitAudit) {
    btnEmitAudit.addEventListener("click", async () => {
      await fetchJSON("/api/audit", { method: "POST" });
      loadAuditLogs();
      updateKPIs();
    });
  }

  const btnExport = document.getElementById("btn-export-bundle");
  if (btnExport) {
    btnExport.addEventListener("click", async () => {
      const data = await fetchJSON("/api/bundle/export");
      const textarea = document.getElementById("io-bundle-textarea");
      if (textarea && data) {
        textarea.value = JSON.stringify(data, null, 2);
      }
    });
  }

  const btnImport = document.getElementById("btn-import-bundle");
  if (btnImport) {
    btnImport.addEventListener("click", async () => {
      const textarea = document.getElementById("io-bundle-textarea");
      let payload = {};
      try {
        payload = textarea && textarea.value ? JSON.parse(textarea.value) : {};
      } catch (e) {}
      await fetchJSON("/api/bundle/import", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload)
      });
      loadIncidents();
      loadSlaRules();
      loadRunbooks();
      loadAuditLogs();
      updateKPIs();
    });
  }

  const btnRefresh = document.getElementById("btn-refresh-all");
  if (btnRefresh) {
    btnRefresh.addEventListener("click", () => {
      updateKPIs();
      loadIncidents();
      loadSlaRules();
      loadRunbooks();
      loadAuditLogs();
    });
  }

  // Initial data load
  updateKPIs();
  loadIncidents();
  loadSlaRules();
  loadRunbooks();
  loadAuditLogs();
});
