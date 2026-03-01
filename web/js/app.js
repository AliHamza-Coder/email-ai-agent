// ── Navigation ────────────────────────────────────────────────────────────────
function showPage(id) {
  document.querySelectorAll('.page').forEach(p => p.classList.remove('active'));
  document.querySelectorAll('.nav-item').forEach(n => n.classList.remove('active'));
  const page = document.getElementById(`page-${id}`);
  if (page) page.classList.add('active');
  const nav = document.getElementById(`nav-${id}`);
  if (nav) nav.classList.add('active');

  if (id === 'knowledge') loadKnowledge();
  if (id === 'settings') loadStatus();
  if (id === 'dashboard') loadDashboardStats();
}

// ── Toast ─────────────────────────────────────────────────────────────────────
function showToast(msg, type = 'info', duration = 4000) {
  const iconMap = { success: '✅', error: '❌', info: 'ℹ️' };
  const toast = document.createElement('div');
  toast.className = `toast ${type}`;
  toast.innerHTML = `<span>${iconMap[type]}</span><span>${msg}</span>`;
  document.getElementById('toastContainer').appendChild(toast);
  setTimeout(() => toast.remove(), duration);
}

// ── Spinner ───────────────────────────────────────────────────────────────────
function showSpinner(text = 'Processing…') {
  document.getElementById('spinnerText').textContent = text;
  document.getElementById('spinner').classList.add('active');
}
function hideSpinner() {
  document.getElementById('spinner').classList.remove('active');
}

// ── Render email table ────────────────────────────────────────────────────────
function renderEmailTable(emails, targetId) {
  const el = document.getElementById(targetId);
  if (!emails || emails.length === 0) {
    el.innerHTML = `<div class="empty-state"><div class="empty-icon">📭</div><div class="empty-title">No emails found</div><div class="empty-desc">Your inbox is empty or already synced</div></div>`;
    return;
  }
  const rows = emails.map(e => `
    <tr>
      <td><span class="email-sender">${escHtml(e.sender)}</span></td>
      <td class="email-subject">${escHtml(e.subject)}</td>
      <td>${e.date || '—'}</td>
      <td><span class="badge ${statusBadgeClass(e.status)}">${e.status || 'NEW'}</span></td>
    </tr>
  `).join('');
  el.innerHTML = `
    <table class="email-table">
      <thead><tr><th>From</th><th>Subject</th><th>Date</th><th>Status</th></tr></thead>
      <tbody>${rows}</tbody>
    </table>`;
}

function statusBadgeClass(s) {
  const map = { NEW: 'badge-new', PENDING_DRAFT: 'badge-pending', SENT: 'badge-sent', OLD: 'badge-old' };
  return map[s] || 'badge-new';
}

function escHtml(str) {
  return String(str).replace(/[&<>"']/g, m => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
}

// ── Sync Inbox ────────────────────────────────────────────────────────────────
async function doSync() {
  showSpinner('Connecting to Gmail…');
  try {
    const result = await eel.sync_inbox()();
    hideSpinner();
    if (result.error) {
      showToast(`Gmail Error: ${result.error}`, 'error');
      return;
    }
    const emails = result.emails || [];
    const newCount = emails.filter(e => e.status === 'NEW').length;
    document.getElementById('newBadge').textContent = newCount;
    document.getElementById('syncStatus').textContent = `Last synced: ${new Date().toLocaleTimeString()} · ${emails.length} emails`;
    renderEmailTable(emails, 'inboxTable');
    renderEmailTable(emails.slice(0, 6), 'recentEmails');
    loadDashboardStats();
    showToast(`Synced ${emails.length} emails (${newCount} new)`, 'success');
  } catch (e) {
    hideSpinner();
    showToast(`Sync failed: ${e}`, 'error');
  }
}

// ── Dashboard Stats ────────────────────────────────────────────────────────────
async function loadDashboardStats() {
  try {
    const stats = await eel.get_stats()();
    document.getElementById('stat-total').textContent = stats.total ?? '—';
    document.getElementById('stat-new').textContent = stats.new ?? '—';
    document.getElementById('stat-pending').textContent = stats.pending ?? '—';
    document.getElementById('stat-sent').textContent = stats.sent ?? '—';
  } catch (_) {}
}

// ── Draft Email ───────────────────────────────────────────────────────────────
window._lastDraft = '';

async function draftEmail() {
  const to = document.getElementById('composeTo').value.trim();
  const subject = document.getElementById('composeSubject').value.trim();
  const prompt = document.getElementById('composePrompt').value.trim();

  if (!to || !subject || !prompt) {
    showToast('Please fill in all fields', 'error'); return;
  }

  const btn = document.getElementById('draftBtn');
  btn.disabled = true;
  btn.textContent = '✨ Generating…';
  document.getElementById('draftResult').innerHTML = `
    <div class="empty-state" style="padding:40px 10px">
      <div class="empty-icon" style="animation:spin 1s linear infinite;display:inline-block">⚙️</div>
      <div class="empty-title">AI is writing…</div>
    </div>`;

  try {
    const result = await eel.draft_email(to, subject, prompt)();
    window._lastDraft = result.body || '';
    document.getElementById('draftResult').innerHTML = `
      <div class="draft-result-label">AI GENERATED DRAFT</div>
      <div class="draft-body">${escHtml(window._lastDraft)}</div>`;
    document.getElementById('sendBtn').disabled = false;
    showToast('Draft generated!', 'success');
  } catch (e) {
    showToast(`Draft error: ${e}`, 'error');
    document.getElementById('draftResult').innerHTML = `<div style="color:var(--accent-red);padding:20px">Error: ${e}</div>`;
  } finally {
    btn.disabled = false;
    btn.textContent = '✨ Generate Draft';
  }
}

async function sendEmail() {
  const to = document.getElementById('composeTo').value.trim();
  const subject = document.getElementById('composeSubject').value.trim();
  if (!window._lastDraft) { showToast('Generate a draft first', 'error'); return; }

  showSpinner('Sending via Gmail…');
  try {
    const result = await eel.send_email(to, subject, window._lastDraft)();
    hideSpinner();
    if (result.success) {
      showToast('Email sent successfully!', 'success');
      document.getElementById('composeTo').value = '';
      document.getElementById('composeSubject').value = '';
      document.getElementById('composePrompt').value = '';
      document.getElementById('sendBtn').disabled = true;
      document.getElementById('draftResult').innerHTML = `<div class="empty-state" style="padding:40px"><div class="empty-icon">🚀</div><div class="empty-title">Sent!</div></div>`;
      window._lastDraft = '';
      loadDashboardStats();
    } else {
      showToast(`Send failed: ${result.error}`, 'error');
    }
  } catch (e) {
    hideSpinner();
    showToast(`Error: ${e}`, 'error');
  }
}

// ── Agent Workflow ────────────────────────────────────────────────────────────
async function runAgent() {
  const btn = document.getElementById('runAgentBtn');
  btn.disabled = true;
  btn.textContent = '⏳ Running…';
  const log = document.getElementById('agentLog');
  log.innerHTML = '';

  const steps = ['step1','step2','step3','step4'];
  steps.forEach(s => {
    document.getElementById(s).className = 'workflow-step';
    const sn = s.replace('step','sn');
    document.getElementById(sn).textContent = s.replace('step','');
  });

  function logLine(text, cls = '') {
    log.innerHTML += `<div class="${cls}">${escHtml(text)}</div>`;
    log.scrollTop = log.scrollHeight;
  }

  async function animateStep(idx, label) {
    document.getElementById(`step${idx}`).classList.add('running');
    logLine(`[AGENT] Starting: ${label}`, 'log-agent');
    await new Promise(r => setTimeout(r, 800));
  }
  async function completeStep(idx) {
    document.getElementById(`step${idx}`).classList.remove('running');
    document.getElementById(`step${idx}`).classList.add('done');
    document.getElementById(`sn${idx}`).textContent = '✓';
  }

  try {
    logLine('[INFO] CrewAI workflow initiated…', 'log-info');
    await animateStep(1, 'Search Gmail Inbox');
    await animateStep(2, 'Analyze & Summarize emails');

    const result = await eel.run_agent_workflow()();

    await completeStep(1);
    await completeStep(2);
    await animateStep(3, 'Draft Responses');
    await new Promise(r => setTimeout(r, 600));
    await completeStep(3);
    await animateStep(4, 'Final Review');
    await new Promise(r => setTimeout(r, 400));
    await completeStep(4);

    logLine('\n[SUCCESS] Workflow complete!', 'log-success');
    logLine('─'.repeat(50));
    logLine(result.output || 'No output returned.', 'log-prompt');
    showToast('Agent workflow complete!', 'success');
    loadDashboardStats();
  } catch (e) {
    logLine(`[ERROR] ${e}`, 'log-error');
    showToast(`Agent error: ${e}`, 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = '▶ Run Agent';
  }
}

// ── Knowledge Base ────────────────────────────────────────────────────────────
async function loadKnowledge() {
  try {
    const data = await eel.get_knowledge()();
    document.getElementById('kbEditor').value = data;
  } catch (_) {}
}

async function saveKnowledge() {
  const content = document.getElementById('kbEditor').value;
  try {
    await eel.save_knowledge(content)();
    showToast('Knowledge base saved!', 'success');
  } catch (e) {
    showToast(`Error saving: ${e}`, 'error');
  }
}

async function clearKnowledge() {
  if (!confirm('Clear all knowledge base content?')) return;
  document.getElementById('kbEditor').value = '';
  await saveKnowledge();
}

// ── System Status ────────────────────────────────────────────────────────────
async function loadStatus() {
  try {
    const s = await eel.get_system_status()();
    const setVal = (id, val, good) => {
      document.getElementById(id).textContent = val;
      document.getElementById(id).style.color = good ? 'var(--accent-green)' : 'var(--accent-red)';
    };
    setVal('statusGroq', s.groq ? '✅ Connected' : '❌ Missing', s.groq);
    setVal('statusGmail', s.gmail ? '✅ Authorized' : '❌ Not Linked', s.gmail);
    setVal('statusDb', s.db ? '✅ Ready' : '❌ Error', s.db);
    document.getElementById('statusPython').textContent = s.python;
    document.getElementById('statusPython').style.color = 'var(--accent-cyan)';
  } catch (_) {}
}

// ── Init ──────────────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  loadDashboardStats();
  loadStatus();
});
