document.addEventListener('DOMContentLoaded', () => {
  const tabs = ['incidents', 'sla', 'runbooks', 'audit'];
  tabs.forEach(t => {
    document.getElementById(`tab-${t}`).addEventListener('click', () => {
      tabs.forEach(tab => document.getElementById(`pane-${tab}`).style.display = 'none');
      document.getElementById(`pane-${t}`).style.display = 'block';
    });
  });

  const api = async (path, method = 'GET', body = null) => {
    const options = { method, headers: { 'Content-Type': 'application/json' } };
    if (body) options.body = JSON.stringify(body);
    return fetch(path, options).then(r => r.json());
  };

  document.getElementById('btn-new-incident').addEventListener('click', () => document.getElementById('modal-new-incident').style.display = 'block');
  
  document.getElementById('btn-create-incident-confirm').addEventListener('click', async () => {
    await api('/api/incidents', 'POST', { title: document.getElementById('input-incident-title').value });
    document.getElementById('modal-new-incident').style.display = 'none';
    // Refresh logic would go here
  });

  document.getElementById('btn-add-sla-rule').addEventListener('click', async () => {
    const rule = await api('/api/sla/rules', 'POST', { name: document.getElementById('input-sla-rule').value });
    const li = document.createElement('li'); li.textContent = rule.name;
    document.getElementById('sla-rules-list').appendChild(li);
  });

  document.getElementById('btn-add-runbook').addEventListener('click', async () => {
    const rb = await api('/api/runbooks', 'POST', { name: document.getElementById('input-runbook-name').value });
    const li = document.createElement('li'); li.textContent = rb.name;
    document.getElementById('runbook-list').appendChild(li);
  });

  document.getElementById('btn-export-bundle').addEventListener('click', async () => {
    const data = await api('/api/bundle/export');
    document.getElementById('io-bundle-textarea').value = JSON.stringify(data);
  });
});