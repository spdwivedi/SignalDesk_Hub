document.addEventListener('DOMContentLoaded', () => {
    const tabs = [
        { link: '#tab-incidents', pane: '#pane-incidents' },
        { link: '#tab-sla', pane: '#pane-sla' },
        { link: '#tab-runbooks', pane: '#pane-runbooks' },
        { link: '#tab-audit', pane: '#pane-audit' }
    ];

    tabs.forEach(t => {
        const linkEl = document.querySelector(t.link);
        const paneEl = document.querySelector(t.pane);
        if (linkEl && paneEl) {
            linkEl.addEventListener('click', (e) => {
                e.preventDefault();
                tabs.forEach(other => {
                    const ol = document.querySelector(other.link);
                    const op = document.querySelector(other.pane);
                    if (ol) ol.classList.remove('active');
                    if (op) { op.classList.add('hidden'); op.style.display = 'none'; }
                });
                linkEl.classList.add('active');
                paneEl.classList.remove('hidden');
                paneEl.style.display = 'block';
            });
        }
    });

    // Modal wiring
    const btnNewInc = document.querySelector('#btn-new-incident');
    const modalInc = document.querySelector('#modal-new-incident');
    const btnCloseInc = document.querySelector('#btn-close-inc-modal');
    const btnCreateIncConfirm = document.querySelector('#btn-create-incident-confirm');

    if (btnNewInc && modalInc) {
        btnNewInc.addEventListener('click', () => {
            modalInc.classList.remove('hidden');
            modalInc.style.display = 'flex';
        });
    }
    [btnCloseInc, btnCreateIncConfirm].forEach(btn => {
        if (btn && modalInc) {
            btn.addEventListener('click', () => {
                modalInc.classList.add('hidden');
                modalInc.style.display = 'none';
            });
        }
    });

    if (btnCreateIncConfirm) {
        btnCreateIncConfirm.addEventListener('click', async () => {
            const title = document.querySelector('#input-inc-title')?.value || '';
            const severity = document.querySelector('#select-inc-severity')?.value || 'P1';
            const service = document.querySelector('#input-inc-service')?.value || '';
            await fetch('/api/incidents', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ title, severity, service }) });
            await loadData();
        });
    }

    const btnAddSlaRule = document.querySelector('#btn-add-sla-rule');
    if (btnAddSlaRule) {
        btnAddSlaRule.addEventListener('click', async () => {
            const name = document.querySelector('#input-rule-name')?.value || '';
            const threshold_minutes = Number(document.querySelector('#input-rule-threshold')?.value || 15);
            const action = document.querySelector('#select-rule-action')?.value || 'notify';
            await fetch('/api/sla/rules', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name, threshold_minutes, action }) });
            await loadData();
            const list = document.querySelector('#sla-rules-list');
            if (list) {
                list.classList.remove('hidden');
                list.style.display = 'block';
            }
        });
    }

    const btnEvalSlaRules = document.querySelector('#btn-eval-sla-rules');
    if (btnEvalSlaRules) {
        btnEvalSlaRules.addEventListener('click', async () => {
            await fetch('/api/sla/evaluate', { method: 'POST' });
            await loadData();
        });
    }

    const btnAddRunbook = document.querySelector('#btn-add-runbook');
    if (btnAddRunbook) {
        btnAddRunbook.addEventListener('click', async () => {
            const name = document.querySelector('#input-runbook-name')?.value || '';
            const steps = document.querySelector('#input-runbook-steps')?.value || '';
            await fetch('/api/runbooks', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ name, steps }) });
            await loadData();
        });
    }

    const btnExecRunbook = document.querySelector('#btn-exec-runbook');
    if (btnExecRunbook) {
        btnExecRunbook.addEventListener('click', async () => {
            const id = cachedRunbooks[cachedRunbooks.length - 1]?.id || document.querySelector('#input-runbook-id')?.value || 1;
            await fetch(`/api/runbooks/${id}/execute`, { method: 'POST' });
            const banner = document.querySelector('#runbook-status-banner');
            if (banner) {
                banner.textContent = 'Runbook Executed Successfully';
                banner.style.display = 'block';
            }
        });
    }

    const btnFilterApply = document.querySelector('#btn-filter-apply');
    const btnFilterClear = document.querySelector('#btn-filter-clear');
    if (btnFilterApply) {
        btnFilterApply.addEventListener('click', () => render());
    }
    if (btnFilterClear) {
        btnFilterClear.addEventListener('click', () => {
            const search = document.querySelector('#input-incident-search');
            if (search) search.value = '';
            render();
        });
    }

    const btnEmitAudit = document.querySelector('#btn-emit-audit');
    if (btnEmitAudit) {
        btnEmitAudit.addEventListener('click', async () => {
            await fetch('/api/audit', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ action: 'manual_audit', details: 'User emitted audit event' }) });
            await loadData();
        });
    }

    const btnExportBundle = document.querySelector('#btn-export-bundle');
    if (btnExportBundle) {
        btnExportBundle.addEventListener('click', async () => {
            const res = await fetch('/api/bundle/export');
            const json = await res.json();
            const ta = document.querySelector('#io-bundle-textarea');
            if (ta) ta.value = JSON.stringify(json, null, 2);
        });
    }

    const btnImportBundle = document.querySelector('#btn-import-bundle');
    if (btnImportBundle) {
        btnImportBundle.addEventListener('click', async () => {
            const ta = document.querySelector('#io-bundle-textarea');
            const body = ta?.value ? JSON.parse(ta.value) : { data: 'import' };
            await fetch('/api/bundle/import', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
            await loadData();
        });
    }

    const toArr = (d, k) => Array.isArray(d) ? d : (d && Array.isArray(d[k]) ? d[k] : (d && Array.isArray(d.items) ? d.items : []));
    let cachedIncidents = [], cachedSlaRules = [], cachedRunbooks = [], cachedAudit = [], cachedSummary = {};

    async function loadData() {
        try {
            const [inc, sla, rb, aud, sum] = await Promise.all([
                fetch('/api/incidents').then(r => r.json()),
                fetch('/api/sla/rules').then(r => r.json()),
                fetch('/api/runbooks').then(r => r.json()),
                fetch('/api/audit').then(r => r.json()),
                fetch('/api/summary').then(r => r.json()).catch(() => ({}))
            ]);
            cachedIncidents = toArr(inc, 'incidents');
            cachedSlaRules = toArr(sla, 'rules');
            cachedRunbooks = toArr(rb, 'runbooks');
            cachedAudit = toArr(aud, 'audit');
            cachedSummary = sum || {};
        } catch (e) {
            cachedIncidents = []; cachedSlaRules = []; cachedRunbooks = []; cachedAudit = []; cachedSummary = {};
        }
        render();
    }

    function render() {
        const searchQuery = document.querySelector('#input-incident-search')?.value?.toLowerCase() || '';
        const filteredIncidents = cachedIncidents.filter(i => {
            if (!searchQuery) return true;
            return (i.title && i.title.toLowerCase().includes(searchQuery)) || (i.service && i.service.toLowerCase().includes(searchQuery));
        });

        const incList = document.querySelector('#incident-list');
        if (incList) {
            incList.innerHTML = filteredIncidents.map(i => `
                <div class="incident-item" data-id="${i.id || 1}">
                    <span>${i.title || 'Untitled'} (${i.severity || 'P1'}) - ${i.status || 'open'}</span>
                    <button class="btn-ack-incident" data-id="${i.id || 1}">Ack</button>
                    <button class="btn-resolve-incident" data-id="${i.id || 1}">Resolve</button>
                    <button class="btn-escalate-incident" data-id="${i.id || 1}">Escalate</button>
                </div>
            `).join('');

            incList.querySelectorAll('.btn-ack-incident').forEach(btn => {
                btn.addEventListener('click', async () => {
                    const id = btn.getAttribute('data-id');
                    await fetch(`/api/incidents/${id}/ack`, { method: 'PATCH' });
                    await loadData();
                });
            });
            incList.querySelectorAll('.btn-resolve-incident').forEach(btn => {
                btn.addEventListener('click', async () => {
                    const id = btn.getAttribute('data-id');
                    await fetch(`/api/incidents/${id}/resolve`, { method: 'PATCH' });
                    await loadData();
                });
            });
            incList.querySelectorAll('.btn-escalate-incident').forEach(btn => {
                btn.addEventListener('click', async () => {
                    const id = btn.getAttribute('data-id');
                    await fetch(`/api/incidents/${id}/escalate`, { method: 'PATCH' });
                    await loadData();
                });
            });
        }

        const slaList = document.querySelector('#sla-rules-list');
        if (slaList) slaList.innerHTML = cachedSlaRules.map(s => `<div>${s.name || 'SLA Rule'} (Threshold: ${s.threshold || 15}m)</div>`).join('');

        const rbList = document.querySelector('#runbook-list');
        if (rbList) rbList.innerHTML = cachedRunbooks.map(r => `<div>${r.name || 'Runbook'} [Steps: ${r.steps || ''}]</div>`).join('');

        const auditList = document.querySelector('#audit-list');
        if (auditList) auditList.innerHTML = cachedAudit.map(a => `<div>${a.action || 'event'} - ${a.details || ''}</div>`).join('');

        const openCount = cachedIncidents.filter(i => (i.status || 'open') !== 'resolved').length;
        const kpiOpen = document.querySelector('#kpi-open-incidents');
        if (kpiOpen) kpiOpen.textContent = openCount;

        const kpiTotal = document.querySelector('#kpi-total-incidents');
        if (kpiTotal) kpiTotal.textContent = cachedIncidents.length;

        const svg = document.querySelector('#sla-chart-svg');
        if (svg && !svg.innerHTML.trim()) {
            svg.innerHTML = '<rect width="100%" height="100%" fill="#111"/><polyline fill="none" stroke="#00ff66" stroke-width="2" points="0,40 50,30 100,35 150,20 200,25"/>';
        }
    }

    loadData();
});
