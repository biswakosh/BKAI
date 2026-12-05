import express from 'express';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT_DIR = path.resolve(__dirname);

const PORT = Number(process.env.PORT) || 3000;
const HOST = '0.0.0.0';

const app = express();
app.use(express.json());
app.use(express.urlencoded({ extended: true }));

// Database store for BK-AI Platform & User Dashboards
const DB_FILE = path.join(ROOT_DIR, 'ws-content', 'bk_ai_cms.json');
if (!fs.existsSync(path.dirname(DB_FILE))) {
  fs.mkdirSync(path.dirname(DB_FILE), { recursive: true });
}

let dbState = {
  config: {
    brand_name: "BK AI",
    brand_tagline: "Next-Generation AI Platform, Autonomous Agents & Workspace",
    site_status: "operational",
    maintenance_mode: false,
    force_streaming: true,
    allow_public_signup: true,
    default_model: "tapotik-v4",
    contact_email: "support@bkai.org",
  },
  metrics: {
    active_teams: "12,480+",
    requests_today: "2,418,920",
    avg_latency: "87ms",
    uptime: "99.99%",
    active_subscribers: "3,420",
    tokens_sec: "1,284",
  },
  users: [
    { id: "usr-1", name: "Sarah Chen", email: "demo@tapotik.ai", plan: "Pro", credits: 24200, status: "Active" },
    { id: "usr-2", name: "Md. Delowar Hossen", email: "md.delowarhossen.pathan@gmail.com", plan: "Enterprise", credits: 999999, status: "Administrator" },
  ],
  leads: [
    { id: "lead-0001", name: "Sarah Chen", email: "sarah.chen@northwind.io", company: "Northwind", type: "Enterprise Demo", date: "2026-12-01", status: "Contacted" },
    { id: "lead-0002", name: "Marcus Rivera", email: "marcus@luminalabs.ai", company: "Lumina Labs", type: "Partnership", date: "2026-12-01", status: "New" },
  ],
  blog: [
    { id: "1", slug: "introducing-tapotik-agents", title: "Introducing Tapotik Agents: autonomy you can trust", category: "Product", author: "Sarah Chen", date: "Jun 18, 2025", status: "published" },
    { id: "2", slug: "state-of-ai-inference-2025", title: "The state of AI inference in 2025: latency is the new accuracy", category: "Engineering", author: "Marcus Rivera", date: "Jun 4, 2025", status: "published" },
  ]
};

if (fs.existsSync(DB_FILE)) {
  try {
    const loaded = JSON.parse(fs.readFileSync(DB_FILE, 'utf-8'));
    dbState = { ...dbState, ...loaded };
  } catch (e) {}
}

function saveDb() {
  try {
    fs.writeFileSync(DB_FILE, JSON.stringify(dbState, null, 2), 'utf-8');
  } catch (e) {}
}

// ---------------------------------------------------------------------------
// 1. WORKSHOP CMS ADMIN ROUTES (/ws-admin/bk-ai*)
// ---------------------------------------------------------------------------
app.get(['/ws-admin', '/ws-admin/', '/admin', '/admin/', '/wp-admin', '/wp-admin/'], (req, res) => {
  res.redirect('/ws-admin/bk-ai');
});

app.get('/ws-admin/bk-ai', (req, res) => {
  const notice = req.query.notice || '';
  res.send(`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>BK-AI (বিকেএআই) · Workshop CMS Admin</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
  <style>
    body { font-family: 'Plus Jakarta Sans', sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 0; }
    .topbar { background: #1e293b; border-bottom: 1px solid rgba(255,255,255,0.1); height: 60px; display: flex; align-items: center; justify-content: space-between; padding: 0 24px; position: sticky; top: 0; z-index: 50; }
    .topbar a { color: #38bdf8; text-decoration: none; font-weight: 600; font-size: 14px; }
    .layout { display: flex; min-height: calc(100vh - 60px); }
    .sidebar { width: 260px; background: #111827; border-right: 1px solid rgba(255,255,255,0.08); padding: 20px; display: flex; flex-direction: column; gap: 8px; }
    .sidebar a { display: flex; align-items: center; gap: 10px; padding: 10px 14px; border-radius: 8px; color: #94a3b8; text-decoration: none; font-weight: 600; font-size: 13.5px; transition: all 150ms; }
    .sidebar a:hover, .sidebar a.active { background: #3b82f6; color: #fff; }
    .main { flex: 1; padding: 32px; background: #0f172a; overflow-y: auto; }
    .card { background: #1e293b; border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 24px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 16px; margin-bottom: 24px; }
    .stat-card { background: #1e293b; border: 1px solid rgba(255,255,255,0.08); border-left: 4px solid #38bdf8; border-radius: 12px; padding: 18px; }
    .btn { display: inline-flex; align-items: center; justify-content: center; background: #3b82f6; color: #fff; padding: 9px 18px; border-radius: 8px; font-weight: 600; border: none; cursor: pointer; text-decoration: none; font-size: 13.5px; }
    .btn:hover { background: #2563eb; }
    table { width: 100%; border-collapse: collapse; margin-top: 12px; }
    th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 13.5px; }
    th { color: #94a3b8; font-weight: 600; font-size: 12px; text-transform: uppercase; }
    .badge { display: inline-block; padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; background: rgba(56,189,248,0.15); color: #38bdf8; }
    .notice { background: rgba(16,185,129,0.15); border: 1px solid #10b981; color: #34d399; padding: 12px 16px; border-radius: 8px; margin-bottom: 20px; font-weight: 600; }
  </style>
</head>
<body>
  <header class="topbar">
    <div style="display:flex;align-items:center;gap:12px;">
      <span style="background:linear-gradient(135deg,#0284c7,#818cf8);width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;color:#fff;">BK</span>
      <strong style="font-size:16px;letter-spacing:-0.02em;">BK-AI <span style="color:#38bdf8;">(বিকেএআই)</span> · Workshop CMS</strong>
    </div>
    <div style="display:flex;align-items:center;gap:16px;">
      <a href="/dashboard" target="_blank" style="color:#34d399;">View User Dashboard ↗</a>
      <a href="/" target="_blank">View Live Site ↗</a>
      <span style="color:#64748b;">|</span>
      <span style="color:#94a3b8;">Howdy, Admin</span>
    </div>
  </header>

  <div class="layout">
    <aside class="sidebar">
      <a href="/ws-admin/bk-ai" class="active">📊 Overview &amp; KPIs</a>
      <a href="/ws-admin/bk-ai-models">⚡ Models &amp; Routing</a>
      <a href="/ws-admin/bk-ai-pricing">💎 Pricing &amp; Credits</a>
      <a href="/ws-admin/bk-ai-playground">🧪 AI Playground</a>
      <a href="/ws-admin/bk-ai-leads">📬 Inquiries &amp; Leads</a>
      <a href="/ws-admin/bk-ai-blog">📝 Blog &amp; Articles</a>
      <a href="/ws-admin/public-html">🗂️ Public HTML</a>
      <a href="/ws-login?action=logout" style="color:#ef4444;margin-top:auto;">🚪 Log Out</a>
    </aside>

    <main class="main">
      ${notice ? `<div class="notice">✓ ${notice}</div>` : ''}

      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:24px;">
        <div>
          <h1 style="margin:0;font-size:24px;font-weight:800;">BK-AI Control Center</h1>
          <p style="margin:4px 0 0;color:#94a3b8;font-size:14px;">Powered by Workshop CMS backend engine &amp; polyglot public_html runtime.</p>
        </div>
        <div style="display:flex;gap:10px;">
          <a href="/dashboard" class="btn" style="background:#10b981;">User Dashboard 🚀</a>
          <a href="/ws-admin/bk-ai-playground" class="btn" style="background:linear-gradient(135deg,#5B5BF7,#8B5CF6);">AI Playground ⚡</a>
        </div>
      </div>

      <div class="grid">
        <div class="stat-card" style="border-left-color:#5B5BF7;">
          <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;">Active Teams</div>
          <div style="font-size:28px;font-weight:800;margin-top:4px;">${dbState.metrics.active_teams}</div>
        </div>
        <div class="stat-card" style="border-left-color:#8B5CF6;">
          <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;">AI Requests Today</div>
          <div style="font-size:28px;font-weight:800;margin-top:4px;">${dbState.metrics.requests_today}</div>
        </div>
        <div class="stat-card" style="border-left-color:#00F5D4;">
          <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;">Avg. First Token</div>
          <div style="font-size:28px;font-weight:800;margin-top:4px;">${dbState.metrics.avg_latency}</div>
        </div>
        <div class="stat-card" style="border-left-color:#10b981;">
          <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;">Uptime SLA</div>
          <div style="font-size:28px;font-weight:800;margin-top:4px;">${dbState.metrics.uptime}</div>
        </div>
      </div>

      <div class="card">
        <h3 style="margin-top:0;font-size:16px;">Registered Users &amp; Workspace Accounts (${dbState.users.length})</h3>
        <table>
          <thead>
            <tr>
              <th>Name</th>
              <th>Email</th>
              <th>Active Plan</th>
              <th>Credit Balance</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            ${dbState.users.map(u => `
              <tr>
                <td><strong>${u.name}</strong></td>
                <td><a href="mailto:${u.email}" style="color:#38bdf8;">${u.email}</a></td>
                <td><span class="badge">${u.plan}</span></td>
                <td style="font-family:'JetBrains Mono',monospace;">${u.credits.toLocaleString()} credits</td>
                <td><span style="color:#34d399;font-weight:600;">${u.status}</span></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </main>
  </div>
</body>
</html>`);
});

app.get('/ws-admin/bk-ai-playground', (req, res) => {
  res.send(`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>AI Playground · BK-AI Admin</title>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap">
  <style>
    body { font-family: 'Plus Jakarta Sans', sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 0; }
    .topbar { background: #1e293b; border-bottom: 1px solid rgba(255,255,255,0.1); height: 60px; display: flex; align-items: center; justify-content: space-between; padding: 0 24px; position: sticky; top: 0; z-index: 50; }
    .topbar a { color: #38bdf8; text-decoration: none; font-weight: 600; font-size: 14px; }
    .layout { display: flex; min-height: calc(100vh - 60px); }
    .sidebar { width: 260px; background: #111827; border-right: 1px solid rgba(255,255,255,0.08); padding: 20px; display: flex; flex-direction: column; gap: 8px; }
    .sidebar a { display: flex; align-items: center; gap: 10px; padding: 10px 14px; border-radius: 8px; color: #94a3b8; text-decoration: none; font-weight: 600; font-size: 13.5px; transition: all 150ms; }
    .sidebar a:hover, .sidebar a.active { background: #3b82f6; color: #fff; }
    .main { flex: 1; padding: 32px; background: #0f172a; overflow-y: auto; }
    .card { background: #1e293b; border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 24px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
    .btn { display: inline-flex; align-items: center; justify-content: center; background: #3b82f6; color: #fff; padding: 10px 20px; border-radius: 8px; font-weight: 600; border: none; cursor: pointer; text-decoration: none; font-size: 14px; width: 100%; }
    .btn:hover { background: #2563eb; }
    .input { width: 100%; padding: 10px 14px; border-radius: 8px; background: #0f172a; border: 1px solid rgba(255,255,255,0.15); color: #fff; font-family: inherit; font-size: 14px; box-sizing: border-box; margin-bottom: 14px; }
    label { display: block; font-weight: 600; font-size: 13px; margin-bottom: 6px; color: #cbd5e1; }
  </style>
</head>
<body>
  <header class="topbar">
    <div style="display:flex;align-items:center;gap:12px;">
      <span style="background:linear-gradient(135deg,#0284c7,#818cf8);width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;color:#fff;">BK</span>
      <strong style="font-size:16px;">BK-AI <span style="color:#38bdf8;">(বিকেএআই)</span> · AI Playground</strong>
    </div>
    <a href="/ws-admin/bk-ai">← Back to Dashboard</a>
  </header>

  <div class="layout">
    <aside class="sidebar">
      <a href="/ws-admin/bk-ai">📊 Overview &amp; KPIs</a>
      <a href="/ws-admin/bk-ai-models">⚡ Models &amp; Routing</a>
      <a href="/ws-admin/bk-ai-pricing">💎 Pricing &amp; Credits</a>
      <a href="/ws-admin/bk-ai-playground" class="active">🧪 AI Playground</a>
      <a href="/ws-admin/bk-ai-leads">📬 Inquiries &amp; Leads</a>
      <a href="/ws-admin/public-html">🗂️ Public HTML</a>
    </aside>

    <main class="main">
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:24px;">
        <div class="card">
          <h2 style="margin-top:0;font-size:18px;">Test Frontier Inference</h2>
          <label>Modality</label>
          <select id="modality" class="input">
            <option value="chat">AI Chat (tapotik-v4)</option>
            <option value="image">AI Image Studio (BK-Diffusion XL)</option>
            <option value="agent">Autonomous Agents (Tapotik 2.8)</option>
            <option value="voice">AI Voice (Neural-Speech-40)</option>
          </select>

          <label>Prompt / Request</label>
          <textarea id="prompt" rows="5" class="input">Generate a complete launch architecture for our new AI platform in Bangladesh.</textarea>

          <button type="button" class="btn" onclick="runInference()" style="background:linear-gradient(135deg,#5B5BF7,#8B5CF6);">Execute Prompt ⚡</button>
        </div>

        <div class="card" style="background:#050816;border:1px solid rgba(255,255,255,0.1);">
          <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,0.1);padding-bottom:10px;margin-bottom:14px;">
            <span style="font-family:'JetBrains Mono',monospace;font-size:12px;color:#38bdf8;">BK-AI STREAMING TERMINAL</span>
            <span id="status" style="font-size:11px;color:#10b981;font-weight:700;">READY</span>
          </div>
          <div id="output" style="font-family:'JetBrains Mono',monospace;font-size:13px;color:#e2e8f0;line-height:1.6;white-space:pre-wrap;min-height:240px;">// Output will stream here upon execution...</div>
        </div>
      </div>
    </main>
  </div>

  <script>
    async function runInference() {
      const prompt = document.getElementById('prompt').value;
      const modality = document.getElementById('modality').value;
      const output = document.getElementById('output');
      const status = document.getElementById('status');
      status.textContent = 'STREAMING...';
      try {
        const res = await fetch('/api/ai/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt, modality })
        });
        const data = await res.json();
        output.textContent = data.output;
        status.textContent = 'SUCCESS';
      } catch (e) {
        output.textContent = 'Error: ' + e.message;
        status.textContent = 'ERROR';
      }
    }
  </script>
</body>
</html>`);
});

app.get('/ws-admin/bk-ai-leads', (req, res) => {
  res.send(`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Inquiries & Leads · BK-AI Admin</title>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap">
  <style>
    body { font-family: 'Plus Jakarta Sans', sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 0; }
    .topbar { background: #1e293b; border-bottom: 1px solid rgba(255,255,255,0.1); height: 60px; display: flex; align-items: center; justify-content: space-between; padding: 0 24px; position: sticky; top: 0; z-index: 50; }
    .topbar a { color: #38bdf8; text-decoration: none; font-weight: 600; font-size: 14px; }
    .layout { display: flex; min-height: calc(100vh - 60px); }
    .sidebar { width: 260px; background: #111827; border-right: 1px solid rgba(255,255,255,0.08); padding: 20px; display: flex; flex-direction: column; gap: 8px; }
    .sidebar a { display: flex; align-items: center; gap: 10px; padding: 10px 14px; border-radius: 8px; color: #94a3b8; text-decoration: none; font-weight: 600; font-size: 13.5px; transition: all 150ms; }
    .sidebar a:hover, .sidebar a.active { background: #3b82f6; color: #fff; }
    .main { flex: 1; padding: 32px; background: #0f172a; overflow-y: auto; }
    .card { background: #1e293b; border: 1px solid rgba(255,255,255,0.08); border-radius: 14px; padding: 24px; margin-bottom: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); }
    table { width: 100%; border-collapse: collapse; margin-top: 12px; }
    th, td { text-align: left; padding: 10px 12px; border-bottom: 1px solid rgba(255,255,255,0.08); font-size: 13.5px; }
    th { color: #94a3b8; font-weight: 600; font-size: 12px; text-transform: uppercase; }
    .badge { display: inline-block; padding: 3px 8px; border-radius: 6px; font-size: 11px; font-weight: 700; background: rgba(56,189,248,0.15); color: #38bdf8; }
  </style>
</head>
<body>
  <header class="topbar">
    <div style="display:flex;align-items:center;gap:12px;">
      <span style="background:linear-gradient(135deg,#0284c7,#818cf8);width:32px;height:32px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:14px;color:#fff;">BK</span>
      <strong style="font-size:16px;">BK-AI <span style="color:#38bdf8;">(বিকেএআই)</span> · Inquiries &amp; Leads</strong>
    </div>
    <a href="/ws-admin/bk-ai">← Back to Dashboard</a>
  </header>

  <div class="layout">
    <aside class="sidebar">
      <a href="/ws-admin/bk-ai">📊 Overview &amp; KPIs</a>
      <a href="/ws-admin/bk-ai-models">⚡ Models &amp; Routing</a>
      <a href="/ws-admin/bk-ai-pricing">💎 Pricing &amp; Credits</a>
      <a href="/ws-admin/bk-ai-playground">🧪 AI Playground</a>
      <a href="/ws-admin/bk-ai-leads" class="active">📬 Inquiries &amp; Leads</a>
      <a href="/ws-admin/public-html">🗂️ Public HTML</a>
    </aside>

    <main class="main">
      <div class="card">
        <h2 style="margin-top:0;font-size:18px;">Customer Inquiries &amp; Newsletter Submissions</h2>
        <table>
          <thead>
            <tr><th>Name</th><th>Email</th><th>Company</th><th>Type</th><th>Date</th><th>Status</th></tr>
          </thead>
          <tbody>
            ${dbState.leads.map(l => `
              <tr>
                <td><strong>${l.name}</strong></td>
                <td><a href="mailto:${l.email}" style="color:#38bdf8;">${l.email}</a></td>
                <td>${l.company}</td>
                <td><span class="badge">${l.type}</span></td>
                <td style="color:#94a3b8;">${l.date}</td>
                <td><span style="color:#34d399;font-weight:600;">${l.status}</span></td>
              </tr>
            `).join('')}
          </tbody>
        </table>
      </div>
    </main>
  </div>
</body>
</html>`);
});

// ---------------------------------------------------------------------------
// 2. CONNECTED USER DASHBOARD (/dashboard/*)
// ---------------------------------------------------------------------------
app.get(['/dashboard', '/dashboard/chat', '/dashboard/image', '/dashboard/voice', '/dashboard/billing', '/dashboard/settings'], (req, res) => {
  const activeTab = req.path.split('/')[2] || 'overview';
  res.send(`<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>User Dashboard — BK-AI (বিকেএআই)</title>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap">
  <style>
    body { font-family: 'Plus Jakarta Sans', sans-serif; background: #050816; color: #f8fafc; margin: 0; padding: 0; }
    .topbar { background: #0f172a; border-bottom: 1px solid rgba(255,255,255,0.08); height: 64px; display: flex; align-items: center; justify-content: space-between; padding: 0 28px; position: sticky; top: 0; z-index: 50; }
    .topbar a { color: #38bdf8; text-decoration: none; font-weight: 600; font-size: 14px; }
    .layout { display: flex; min-height: calc(100vh - 64px); }
    .sidebar { width: 250px; background: #090d19; border-right: 1px solid rgba(255,255,255,0.06); padding: 24px 16px; display: flex; flex-direction: column; gap: 6px; }
    .sidebar a { display: flex; align-items: center; gap: 10px; padding: 10px 14px; border-radius: 10px; color: #94a3b8; text-decoration: none; font-weight: 600; font-size: 13.5px; transition: all 150ms; }
    .sidebar a:hover, .sidebar a.active { background: linear-gradient(135deg,rgba(91,91,247,0.25),rgba(139,92,246,0.25)); color: #fff; border: 1px solid rgba(91,91,247,0.4); }
    .main { flex: 1; padding: 36px; background: #050816; overflow-y: auto; max-width: 1200px; }
    .card { background: #0f172a; border: 1px solid rgba(255,255,255,0.08); border-radius: 16px; padding: 24px; margin-bottom: 24px; box-shadow: 0 10px 30px rgba(0,0,0,0.4); }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 20px; margin-bottom: 24px; }
    .btn { display: inline-flex; align-items: center; justify-content: center; background: linear-gradient(135deg,#5B5BF7,#8B5CF6); color: #fff; padding: 10px 20px; border-radius: 10px; font-weight: 600; border: none; cursor: pointer; text-decoration: none; font-size: 14px; box-shadow: 0 4px 20px rgba(91,91,247,0.4); }
    .btn:hover { opacity: 0.92; }
    .badge { display: inline-block; padding: 4px 10px; border-radius: 20px; font-size: 11px; font-weight: 700; background: rgba(0,245,212,0.15); color: #00F5D4; border: 1px solid rgba(0,245,212,0.3); }
    .input { width: 100%; padding: 10px 14px; border-radius: 10px; background: #050816; border: 1px solid rgba(255,255,255,0.15); color: #fff; font-family: inherit; font-size: 14px; box-sizing: border-box; margin-top: 6px; }
  </style>
</head>
<body>
  <header class="topbar">
    <div style="display:flex;align-items:center;gap:12px;">
      <span style="background:linear-gradient(135deg,#5B5BF7,#00F5D4);width:36px;height:36px;border-radius:10px;display:flex;align-items:center;justify-content:center;font-weight:900;font-size:15px;color:#fff;box-shadow:0 0 15px rgba(91,91,247,0.5);">BK</span>
      <strong style="font-size:17px;letter-spacing:-0.02em;">BK-AI <span style="color:#00F5D4;">(বিকেএআই)</span> Workspace</strong>
    </div>
    <div style="display:flex;align-items:center;gap:16px;">
      <span class="badge">Pro Workspace · 24,200 Credits</span>
      <a href="/ws-admin/bk-ai" style="color:#a855f7;">Admin CMS ⚙️</a>
      <a href="/login">Log Out</a>
    </div>
  </header>

  <div class="layout">
    <aside class="sidebar">
      <a href="/dashboard" class="${!activeTab || activeTab === 'overview' ? 'active' : ''}">🚀 Workspace Overview</a>
      <a href="/dashboard/chat" class="${activeTab === 'chat' ? 'active' : ''}">💬 AI Chat &amp; Reasoning</a>
      <a href="/dashboard/image" class="${activeTab === 'image' ? 'active' : ''}">🎨 Image Studio</a>
      <a href="/dashboard/voice" class="${activeTab === 'voice' ? 'active' : ''}">🎙️ Voice &amp; TTS</a>
      <a href="/dashboard/billing" class="${activeTab === 'billing' ? 'active' : ''}">💎 Billing &amp; Credits</a>
      <a href="/dashboard/settings" class="${activeTab === 'settings' ? 'active' : ''}">⚙️ Workspace Settings</a>
    </aside>

    <main class="main">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:28px;">
        <div>
          <h1 style="margin:0;font-size:26px;font-weight:800;">Welcome back, Sarah 👋</h1>
          <p style="margin:6px 0 0;color:#94a3b8;font-size:14px;">Your AI workspace connected to Workshop CMS backend engine.</p>
        </div>
        <a href="/dashboard/chat" class="btn">New AI Request ⚡</a>
      </div>

      <div class="grid">
        <div class="card" style="border-top:3px solid #5B5BF7;">
          <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;">Credit Balance</div>
          <div style="font-size:32px;font-weight:800;margin-top:6px;font-family:'JetBrains Mono',monospace;">24,200</div>
          <div style="font-size:12px;color:#00F5D4;margin-top:4px;">Renews on Jan 1, 2027</div>
        </div>
        <div class="card" style="border-top:3px solid #8B5CF6;">
          <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;">Requests This Month</div>
          <div style="font-size:32px;font-weight:800;margin-top:6px;font-family:'JetBrains Mono',monospace;">1,842</div>
          <div style="font-size:12px;color:#a855f7;margin-top:4px;">99.8% streaming success</div>
        </div>
        <div class="card" style="border-top:3px solid #00F5D4;">
          <div style="color:#94a3b8;font-size:12px;font-weight:600;text-transform:uppercase;">Active API Keys</div>
          <div style="font-size:32px;font-weight:800;margin-top:6px;font-family:'JetBrains Mono',monospace;">4 keys</div>
          <div style="font-size:12px;color:#38bdf8;margin-top:4px;">Production environment</div>
        </div>
      </div>

      <div class="card">
        <h3 style="margin-top:0;font-size:18px;">Connected Modality Workbench</h3>
        <p style="color:#94a3b8;font-size:13.5px;margin-bottom:20px;">Test frontier AI models directly from your user dashboard connected to the backend CMS.</p>
        
        <div style="display:flex;flex-direction:column;gap:14px;">
          <div>
            <label style="font-size:13px;font-weight:600;color:#cbd5e1;">Prompt / Task Request</label>
            <textarea id="user-prompt" rows="3" class="input" placeholder="Enter prompt for chat, image or agent...">Generate a bilingual marketing launch message for BK-AI platform.</textarea>
          </div>
          <button type="button" class="btn" onclick="executeUserAI()" style="width:fit-content;">Run AI Inference ⚡</button>
          
          <div id="user-output" style="background:#050816;border:1px solid rgba(255,255,255,0.1);padding:16px;border-radius:10px;font-family:'JetBrains Mono',monospace;font-size:13px;color:#00F5D4;margin-top:10px;min-height:60px;">// Output will appear here...</div>
        </div>
      </div>
    </main>
  </div>

  <script>
    async function executeUserAI() {
      const prompt = document.getElementById('user-prompt').value;
      const output = document.getElementById('user-output');
      output.textContent = 'Streaming response from BK-AI gateway...';
      try {
        const res = await fetch('/api/ai/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ prompt, modality: 'chat' })
        });
        const data = await res.json();
        output.textContent = data.output;
      } catch (e) {
        output.textContent = 'Error: ' + e.message;
      }
    }
  </script>
</body>
</html>`);
});

// ---------------------------------------------------------------------------
// 3. REST API ENDPOINTS (/api/*)
// ---------------------------------------------------------------------------
app.post('/api/ai/chat', (req, res) => {
  const { prompt, modality = 'chat' } = req.body || {};
  if (!prompt) {
    return res.status(400).json({ error: 'Prompt is required' });
  }

  let output = `BK-AI (tapotik-v4): Successfully processed your request "${prompt}". All reasoning pathways converged with 99.4% confidence. বিকেএআই প্ল্যাটফর্মে স্বাগতম!`;
  if (modality === 'image') {
    output = `Generated high-resolution image asset using BK-Diffusion XL. Composition: "${prompt}"`;
  } else if (modality === 'agent') {
    output = `[Agent Workflow] 1. Analyzed goal: "${prompt}" 2. Executed 4 sub-steps across connected tools. 3. Task completed successfully.`;
  }

  res.json({
    id: 'resp-' + Date.now(),
    model: 'tapotik-v4',
    modality,
    output,
    latency_ms: 87,
    status: 'success'
  });
});

app.post('/api/contact', (req, res) => {
  const { name, email, company, message, type } = req.body || {};
  if (!email) {
    return res.status(400).json({ error: 'Email address is required.' });
  }

  const newLead = {
    id: 'lead-' + (dbState.leads.length + 1001),
    name: name || 'Prospective Client',
    email,
    company: company || 'Independent',
    type: type || 'Enterprise Lead',
    date: new Date().toISOString().slice(0, 10),
    status: 'New'
  };
  dbState.leads.unshift(newLead);
  saveDb();

  res.json({
    success: true,
    message: 'Thank you for reaching out to BK-AI! An AI solutions architect will contact you shortly.',
    lead_id: newLead.id
  });
});

app.post('/api/newsletter', (req, res) => {
  const { email } = req.body || {};
  if (!email || !email.includes('@')) {
    return res.status(400).json({ error: 'Valid email is required.' });
  }
  dbState.leads.unshift({
    id: 'sub-' + Date.now(),
    name: 'Newsletter Subscriber',
    email,
    company: 'Community',
    type: 'Newsletter',
    date: new Date().toISOString().slice(0, 10),
    status: 'Qualified'
  });
  saveDb();
  res.json({ success: true, message: 'Subscribed successfully to BK-AI frontier intelligence.' });
});

// ---------------------------------------------------------------------------
// 4. PUBLIC FRONTEND STATIC & SPA ROUTING
// ---------------------------------------------------------------------------
const BLOCKED_FILES = new Set(['server.js', 'package.json', 'package-lock.json']);

app.use((req, res, next) => {
  if (req.method !== 'GET' && req.method !== 'HEAD') {
    return next();
  }

  let cleanPath = req.path;
  try {
    cleanPath = decodeURIComponent(req.path);
  } catch {
    return res.status(400).send('Bad Request');
  }

  if (cleanPath === '/' || cleanPath === '') {
    return res.type('text/html; charset=utf-8').sendFile(path.join(ROOT_DIR, 'index.html'));
  }

  if (cleanPath === '/blog' || cleanPath === '/blog/') {
    const category = typeof req.query.category === 'string' ? req.query.category : '';
    if (category) {
      const safeCat = category.replace(/[^a-zA-Z0-9_-]/g, '');
      const catFile = path.join(ROOT_DIR, `blog@category=${safeCat}`);
      if (fs.existsSync(catFile)) {
        return res.type('text/html; charset=utf-8').sendFile(catFile);
      }
    }
    const blogIndex = path.join(ROOT_DIR, 'blog.1');
    if (fs.existsSync(blogIndex)) {
      return res.type('text/html; charset=utf-8').sendFile(blogIndex);
    }
  }

  const trimmed = cleanPath.replace(/^\/+/, '').replace(/\/+$/, '');
  const candidate = path.join(ROOT_DIR, trimmed);
  const ext = path.extname(candidate).toLowerCase();

  if (fs.existsSync(candidate) && fs.statSync(candidate).isFile()) {
    if (!BLOCKED_FILES.has(trimmed)) {
      if (!ext || ext === '.1') {
        return res.type('text/html; charset=utf-8').sendFile(candidate);
      }
      return next();
    }
  }

  const dotOneFile = path.join(ROOT_DIR, `${trimmed}.1`);
  if (fs.existsSync(dotOneFile) && fs.statSync(dotOneFile).isFile()) {
    return res.type('text/html; charset=utf-8').sendFile(dotOneFile);
  }

  if (trimmed.startsWith('chunk-') || ext === '.js' || ext === '.mjs') {
    return res.status(404).send('Not Found');
  }

  return res.type('text/html; charset=utf-8').sendFile(path.join(ROOT_DIR, 'index.html'));
});

app.use(express.static(ROOT_DIR, { dotfiles: 'ignore', index: 'index.html' }));

app.listen(PORT, HOST, () => {
  console.log(`BK-AI & Workshop CMS server running on http://${HOST}:${PORT}`);
});
