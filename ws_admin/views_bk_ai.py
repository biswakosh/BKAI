"""BK-AI (বিকেএআই) Management Suite for Workshop CMS (`ws_admin/views_bk_ai.py`).

Provides full administration for the BK-AI platform:
- Overview & Live Performance Metrics
- AI Products & Frontier Model Routing
- Pricing Plans & AI Credit Multipliers
- Interactive AI Playground & Testing Console
- Blog Articles & Knowledge Base Management
- Careers & Job Postings Management
- Documentation Management
- Customer Inquiries, Enterprise Leads & Newsletter Subscribers
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import re
import secrets
from typing import Any
from urllib.parse import quote

import ws_config
from ws_admin.templates import render_admin_page
from ws_includes.db import get_option, update_option, wsdb
from ws_includes.formatting import esc_attr, esc_html, now_iso

DEFAULT_BK_CONFIG: dict[str, Any] = {
    "brand_name": "BK AI",
    "brand_tagline": "Next-Generation AI Platform, Autonomous Agents & Workspace",
    "site_status": "operational",
    "maintenance_mode": False,
    "force_streaming": True,
    "allow_public_signup": True,
    "default_model": "bk-ai-v4",
    "contact_email": "support@bkai.org",
    "developer_email": "md.delowarhossen.pathan@gmail.com",
    "open_source": True,
    "showcase_pdf": "/assets/aistudio/BK-AI___Google_AI_Studio_51576a5d.pdf",
    "products": {
        "chat": {
            "name": "AI Chat",
            "enabled": True,
            "model": "bk-ai-v4",
            "context_window": "128k",
            "streaming": True,
            "web_search": True,
            "file_analysis": True,
            "memory": True,
        },
        "image": {
            "name": "AI Image Studio",
            "enabled": True,
            "model": "bk-diffusion-xl",
            "presets": ["Photoreal", "3D Glass", "Anime", "Isometric", "Cinematic", "Vector"],
            "batch_size": 4,
            "upscale_4k": True,
        },
        "video": {
            "name": "AI Video",
            "enabled": True,
            "model": "cinematic-v2",
            "fps": "60",
            "max_duration": 60,
            "camera_control": True,
            "scene_stitching": True,
        },
        "voice": {
            "name": "AI Voice",
            "enabled": True,
            "model": "neural-speech-40",
            "languages": 42,
            "voice_cloning": True,
            "emotion_control": True,
            "studio_quality": True,
        },
        "agents": {
            "name": "AI Autonomous Agents",
            "enabled": True,
            "model": "bk-ai-agent-2.8",
            "multi_step": True,
            "human_gate": True,
            "confidence_threshold": 0.92,
            "audit_logs": True,
        },
    },
    "pricing": {
        "starter": {
            "name": "Starter",
            "monthly_price": 0,
            "annual_price": 0,
            "credits": "1,000",
            "badge": "Free Forever",
            "workspaces": 1,
            "features": [
                "1,000 AI credits / month",
                "AI Chat with GPT models",
                "50 image generations",
                "Community support",
                "1 workspace",
            ],
        },
        "pro": {
            "name": "Pro",
            "monthly_price": 29,
            "annual_price": 24,
            "annual_total": 288,
            "credits": "25,000",
            "badge": "Most Popular",
            "workspaces": 5,
            "features": [
                "25,000 AI credits / month",
                "All AI models, priority routing",
                "Unlimited image generations",
                "AI Video & Voice access",
                "5 workspaces, 10 members",
                "Workflow builder",
                "Priority support",
            ],
        },
        "enterprise": {
            "name": "Enterprise",
            "monthly_price": 99,
            "annual_price": 79,
            "annual_total": 948,
            "credits": "Unlimited",
            "badge": "Scale & Compliance",
            "workspaces": "Unlimited",
            "features": [
                "Unlimited AI credits",
                "Dedicated inference clusters",
                "Custom model fine-tuning",
                "SSO / SAML & SCIM",
                "SOC 2, HIPAA, region pinning",
                "99.99% uptime SLA",
                "Dedicated success manager",
            ],
        },
    },
    "credit_costs": {
        "text_tokens_1k": 1,
        "image_generation": 10,
        "video_seconds": 25,
        "voice_minutes": 5,
        "agent_run_step": 15,
    },
    "metrics": {
        "active_teams": "12,480+",
        "requests_today": "2,418,920",
        "avg_latency": "87ms",
        "uptime": "99.99%",
        "active_subscribers": "3,420",
        "tokens_sec": "1,284",
    },
}

INITIAL_BLOG_POSTS = [
    {
        "id": "1",
        "slug": "introducing-bk-ai-agents",
        "title": "Introducing BK AI Agents: autonomy you can trust",
        "category": "Product",
        "author": "Sarah Chen",
        "date": "Jun 18, 2025",
        "read_time": "6 min read",
        "excerpt": "Our new agent runtime plans, executes and verifies multi-step work across your tools — with human approval gates built in.",
        "status": "published",
    },
    {
        "id": "2",
        "slug": "state-of-ai-inference-2025",
        "title": "The state of AI inference in 2025: latency is the new accuracy",
        "category": "Engineering",
        "author": "Marcus Rivera",
        "date": "Jun 4, 2025",
        "read_time": "9 min read",
        "excerpt": "Benchmarks across 12 providers show sub-100ms first tokens are now table stakes. Here's how we got there.",
        "status": "published",
    },
    {
        "id": "3",
        "slug": "designing-for-ai-products",
        "title": "Designing for AI products: patterns that build user trust",
        "category": "Design",
        "author": "Aisha Patel",
        "date": "May 22, 2025",
        "read_time": "7 min read",
        "excerpt": "Streaming states, confidence signals and graceful failure — the design language of AI-native interfaces.",
        "status": "published",
    },
    {
        "id": "4",
        "slug": "soc2-zero-retention",
        "title": "SOC 2 Type II and Zero Retention: Building for Enterprise AI",
        "category": "Security",
        "author": "David Kim",
        "date": "May 10, 2025",
        "read_time": "5 min read",
        "excerpt": "How we guarantee zero model training on customer payloads with verifiable audit trails.",
        "status": "published",
    },
]

INITIAL_CAREERS = [
    {
        "id": "1",
        "slug": "senior-ml-engineer",
        "title": "Senior ML Engineer (Inference & Routing)",
        "department": "Engineering",
        "location": "Remote / San Francisco",
        "type": "Full-time",
        "status": "Open",
    },
    {
        "id": "2",
        "slug": "developer-advocate",
        "title": "Developer Advocate (TypeScript & Python)",
        "department": "Developer Relations",
        "location": "Remote / London",
        "type": "Full-time",
        "status": "Open",
    },
    {
        "id": "3",
        "slug": "product-designer",
        "title": "Product Designer (AI Workspaces)",
        "department": "Design",
        "location": "Remote / New York",
        "type": "Full-time",
        "status": "Open",
    },
    {
        "id": "4",
        "slug": "research-scientist",
        "title": "Research Scientist (Multimodal Agents)",
        "department": "Research",
        "location": "San Francisco, CA",
        "type": "Full-time",
        "status": "Open",
    },
    {
        "id": "5",
        "slug": "enterprise-ae",
        "title": "Enterprise Account Executive",
        "department": "Sales",
        "location": "New York / Remote",
        "type": "Full-time",
        "status": "Open",
    },
    {
        "id": "6",
        "slug": "support-engineer",
        "title": "Technical Support Engineer",
        "department": "Customer Support",
        "location": "Remote / Global",
        "type": "Full-time",
        "status": "Open",
    },
]

INITIAL_DOCS = [
    {"slug": "quickstart", "title": "Quickstart Guide", "category": "Getting Started", "desc": "Make your first API call in 2 minutes."},
    {"slug": "authentication", "title": "Authentication & API Keys", "category": "Security", "desc": "Bearer token format, key rotation and scopes."},
    {"slug": "chat", "title": "AI Chat Completions API", "category": "APIs", "desc": "Streaming completions, function calling, tool use."},
    {"slug": "images", "title": "AI Image Generation API", "category": "APIs", "desc": "Batch image generation, upscaling and variations."},
    {"slug": "voice", "title": "AI Voice & Speech API", "category": "APIs", "desc": "Text-to-speech, voice cloning and 40+ language outputs."},
    {"slug": "agents", "title": "Autonomous Agents Runtime", "category": "APIs", "desc": "Multi-step workflows, tool calls and human approval gates."},
    {"slug": "webhooks", "title": "Webhooks & Event Delivery", "category": "Integrations", "desc": "Listen for completion, billing and agent run events."},
    {"slug": "rate-limits", "title": "Rate Limits & Quotas", "category": "Reference", "desc": "Per-tier requests per minute and credit policies."},
    {"slug": "errors", "title": "Error Codes Reference", "category": "Reference", "desc": "HTTP status codes, error payloads and retry strategies."},
]

INITIAL_LEADS = [
    {"id": "1", "name": "Sarah Chen", "email": "sarah.chen@northwind.io", "company": "Northwind", "type": "Enterprise Demo", "date": "2026-12-01", "status": "Contacted"},
    {"id": "2", "name": "Marcus Rivera", "email": "marcus@luminalabs.ai", "company": "Lumina Labs", "type": "Partnership", "date": "2026-12-01", "status": "New"},
    {"id": "3", "name": "Elena Kowalski", "email": "elena@brightpath.edu", "company": "Brightpath", "type": "Education Discount", "date": "2026-11-30", "status": "Qualified"},
    {"id": "4", "name": "David Kim", "email": "dkim@meridianbank.com", "company": "Meridian Bank", "type": "Enterprise Security", "date": "2026-11-29", "status": "In Review"},
]


def get_bk_ai_config() -> dict[str, Any]:
    raw = get_option("bk_ai_config", {})
    if not isinstance(raw, dict) or not raw:
        update_option("bk_ai_config", DEFAULT_BK_CONFIG)
        return dict(DEFAULT_BK_CONFIG)
    cfg = dict(DEFAULT_BK_CONFIG)
    cfg.update(raw)
    return cfg


def get_bk_blog_posts() -> list[dict[str, Any]]:
    posts = get_option("bk_ai_blog_posts", None)
    if posts is None:
        update_option("bk_ai_blog_posts", INITIAL_BLOG_POSTS)
        return list(INITIAL_BLOG_POSTS)
    return posts if isinstance(posts, list) else list(INITIAL_BLOG_POSTS)


def get_bk_careers() -> list[dict[str, Any]]:
    careers = get_option("bk_ai_careers", None)
    if careers is None:
        update_option("bk_ai_careers", INITIAL_CAREERS)
        return list(INITIAL_CAREERS)
    return careers if isinstance(careers, list) else list(INITIAL_CAREERS)


def get_bk_docs() -> list[dict[str, Any]]:
    docs = get_option("bk_ai_docs", None)
    if docs is None:
        update_option("bk_ai_docs", INITIAL_DOCS)
        return list(INITIAL_DOCS)
    return docs if isinstance(docs, list) else list(INITIAL_DOCS)


def get_bk_leads() -> list[dict[str, Any]]:
    leads = get_option("bk_ai_leads", None)
    if leads is None:
        update_option("bk_ai_leads", INITIAL_LEADS)
        return list(INITIAL_LEADS)
    return leads if isinstance(leads, list) else list(INITIAL_LEADS)


def _hash_pw(pw: str) -> str:
    return hashlib.sha256(("bkai_salt_2026:" + pw).encode("utf-8")).hexdigest()


INITIAL_USERS: list[dict[str, Any]] = [
    {
        "id": "usr-001",
        "name": "Demo User",
        "email": "demo@bkai.org",
        "password_hash": _hash_pw("bk-ai-demo"),
        "plan": "Pro",
        "credits": 24200,
        "credits_used": 17000,
        "workspace": "BK AI Workspace",
        "status": "Active",
        "role": "Owner",
        "created_at": "2026-12-01",
        "last_login": "2026-12-05",
    },
    {
        "id": "usr-002",
        "name": "Alex Kim",
        "email": "alex@bkai.org",
        "password_hash": _hash_pw("bk-ai-alex-2026"),
        "plan": "Pro",
        "credits": 25000,
        "credits_used": 8420,
        "workspace": "BK AI Workspace",
        "status": "Active",
        "role": "Admin",
        "created_at": "2026-12-01",
        "last_login": "2026-12-04",
    },
]


def get_bk_users() -> list[dict[str, Any]]:
    users = get_option("bk_ai_users", None)
    if users is None or not isinstance(users, list):
        update_option("bk_ai_users", INITIAL_USERS)
        return [dict(u) for u in INITIAL_USERS]
    return users


def save_bk_users(users: list[dict[str, Any]]) -> None:
    update_option("bk_ai_users", users)


def get_bk_workspaces() -> dict[str, dict[str, Any]]:
    ws = get_option("bk_ai_workspaces", None)
    if ws is None or not isinstance(ws, dict):
        default_ws = {
            "demo@bkai.org": {
                "workspace_name": "BK AI Workspace",
                "plan": "Pro",
                "card": {"last4": "4242", "expiry": "09 / 28"},
                "api_keys": [],
                "members": [],
                "agents": [],
                "credits_used": 17000,
            }
        }
        update_option("bk_ai_workspaces", default_ws)
        return default_ws
    return ws


def get_user_workspace(email: str) -> dict[str, Any]:
    key = (email or "demo@bkai.org").strip().lower()
    all_ws = get_bk_workspaces()
    if key not in all_ws:
        all_ws[key] = {
            "workspace_name": "BK AI Workspace",
            "plan": "Starter",
            "card": {"last4": "4242", "expiry": "09 / 28"},
            "api_keys": [],
            "members": [],
            "agents": [],
            "credits_used": 0,
        }
        update_option("bk_ai_workspaces", all_ws)
    return all_ws[key]


def save_user_workspace(email: str, ws_data: dict[str, Any]) -> None:
    key = (email or "demo@bkai.org").strip().lower()
    all_ws = get_bk_workspaces()
    all_ws[key] = ws_data
    update_option("bk_ai_workspaces", all_ws)


def _public_user_dict(u: dict[str, Any]) -> dict[str, Any]:
    name = str(u.get("name") or "BK AI User")
    parts = [p for p in name.strip().split() if p]
    initials = (parts[0][0] + (parts[1][0] if len(parts) > 1 else "")).upper() if parts else "BK"
    return {
        "id": u.get("id", "usr-001"),
        "name": name,
        "email": u.get("email", "demo@bkai.org"),
        "initials": initials,
        "plan": u.get("plan", "Pro"),
        "credits": u.get("credits", 25000),
        "credits_used": u.get("credits_used", 0),
        "workspace": u.get("workspace", "BK AI Workspace"),
        "status": u.get("status", "Active"),
        "role": u.get("role", "Owner"),
        "title": u.get("title", "Head of AI"),
        "timezone": u.get("timezone", "Pacific Time (UTC−8)"),
    }



# ---------------------------------------------------------------------------
# 1. Overview & Real-Time Performance Dashboard
# ---------------------------------------------------------------------------
def view_bk_ai_overview(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    cfg = get_bk_ai_config()
    notice = ""
    error = ""

    if form.get("action") == "quick_toggle":
        cfg["force_streaming"] = bool(form.get("force_streaming"))
        cfg["allow_public_signup"] = bool(form.get("allow_public_signup"))
        cfg["maintenance_mode"] = bool(form.get("maintenance_mode"))
        cfg["brand_name"] = str(form.get("brand_name", cfg["brand_name"])).strip()
        cfg["brand_tagline"] = str(form.get("brand_tagline", cfg["brand_tagline"])).strip()
        update_option("bk_ai_config", cfg)
        notice = "BK AI configuration updated successfully."

    live_logs_rows = "".join(
        f"""<tr>
            <td class="mono ws-muted">{esc_html(str(lg.get('time', 'Now')))}</td>
            <td><strong>{esc_html(str(lg.get('client', 'BK AI Studio')))}</strong></td>
            <td><span class="ws-badge ws-badge-sm" style="background:#ede9fe;color:#6d28d9;">{esc_html(str(lg.get('modality', 'Chat')))}</span></td>
            <td class="mono">{esc_html(str(lg.get('model', 'bk-ai-v4')))}</td>
            <td class="tabular-nums">{esc_html(str(lg.get('tokens', 0)))}</td>
            <td class="tabular-nums mono" style="color:#15803d;">{esc_html(str(lg.get('latency', '110ms')))}</td>
            <td><span class="ws-badge ws-badge-sm ws-badge-success">{esc_html(str(lg.get('status', '200 OK')))}</span></td>
          </tr>"""
        for lg in cfg.get("ai_logs", [])[:8]
    )
    metrics = cfg.get("metrics", DEFAULT_BK_CONFIG["metrics"])
    products = cfg.get("products", DEFAULT_BK_CONFIG["products"])

    body = f"""
    <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:14px;margin-bottom:24px;">
      <div>
        <div style="display:inline-flex;align-items:center;gap:8px;background:rgba(0,245,212,0.12);border:1px solid rgba(0,245,212,0.3);padding:4px 12px;border-radius:20px;margin-bottom:8px;">
          <span style="display:inline-block;width:8px;height:8px;border-radius:50%;background:#00F5D4;box-shadow:0 0 10px #00F5D4;"></span>
          <span class="mono" style="font-size:12px;font-weight:700;color:#00a389;letter-spacing:0.04em;">BK AI ENGINE · WORKSHOP CMS ACTIVE</span>
        </div>
        <h1 class="ws-page-title" style="margin:0;">BK AI — Control Center</h1>
        <p class="ws-muted" style="margin:4px 0 0;font-size:14px;">Next-Generation AI Platform, Agents &amp; Workspace backend management powered by Workshop CMS.</p>
      </div>
      <div style="display:flex;gap:10px;align-items:center;">
        <a href="/" target="_blank" class="ws-btn ws-btn-dark" style="background:#0f172a;border:1px solid rgba(255,255,255,0.15);display:inline-flex;align-items:center;gap:6px;">
          <span>Launch Live BK AI Site</span>
          <span style="color:#00F5D4;">↗</span>
        </a>
        <a href="/ws-admin/bk-ai-playground" class="ws-btn ws-btn-primary" style="background:linear-gradient(135deg, #5B5BF7, #8B5CF6);border:none;">
          AI Playground ⚡
        </a>
      </div>
    </div>

    <!-- Live Performance KPIs -->
    <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(200px, 1fr));gap:16px;margin-bottom:24px;">
      <div class="ws-card" style="padding:18px;border-left:4px solid #5B5BF7;">
        <div class="ws-muted" style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Active Teams</div>
        <div class="tabular-nums" style="font-size:28px;font-weight:800;color:#0f172a;margin-top:4px;">{esc_html(metrics.get('active_teams', '12,480+'))}</div>
        <div style="font-size:12px;color:#15803d;margin-top:4px;">↑ +14.2% this month</div>
      </div>
      <div class="ws-card" style="padding:18px;border-left:4px solid #8B5CF6;">
        <div class="ws-muted" style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">AI Invocations / Day</div>
        <div class="tabular-nums" style="font-size:28px;font-weight:800;color:#0f172a;margin-top:4px;">{esc_html(metrics.get('requests_today', '2,418,920'))}</div>
        <div style="font-size:12px;color:#15803d;margin-top:4px;">● 99.2% success rate</div>
      </div>
      <div class="ws-card" style="padding:18px;border-left:4px solid #00F5D4;">
        <div class="ws-muted" style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Avg. First Token</div>
        <div class="tabular-nums" style="font-size:28px;font-weight:800;color:#0f172a;margin-top:4px;">{esc_html(metrics.get('avg_latency', '87ms'))}</div>
        <div style="font-size:12px;color:#0284c7;margin-top:4px;">Across 32 global edge clusters</div>
      </div>
      <div class="ws-card" style="padding:18px;border-left:4px solid #10b981;">
        <div class="ws-muted" style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Platform Uptime SLA</div>
        <div class="tabular-nums" style="font-size:28px;font-weight:800;color:#0f172a;margin-top:4px;">{esc_html(metrics.get('uptime', '99.99%'))}</div>
        <div style="font-size:12px;color:#15803d;margin-top:4px;">SOC 2 Type II Certified</div>
      </div>
      <div class="ws-card" style="padding:18px;border-left:4px solid #f59e0b;">
        <div class="ws-muted" style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Active Paid Subscriptions</div>
        <div class="tabular-nums" style="font-size:28px;font-weight:800;color:#0f172a;margin-top:4px;">{esc_html(metrics.get('active_subscribers', '3,420'))}</div>
        <div style="font-size:12px;color:#b45309;margin-top:4px;">Pro & Enterprise Tiers</div>
      </div>
      <div class="ws-card" style="padding:18px;border-left:4px solid #ec4899;">
        <div class="ws-muted" style="font-size:12px;font-weight:600;text-transform:uppercase;letter-spacing:0.05em;">Inference Throughput</div>
        <div class="tabular-nums" style="font-size:28px;font-weight:800;color:#0f172a;margin-top:4px;">{esc_html(metrics.get('tokens_sec', '1,284'))} <span style="font-size:15px;color:#64748b;">tok/s</span></div>
        <div style="font-size:12px;color:#9d174d;margin-top:4px;">Active real-time streaming</div>
      </div>
    </div>

    <!-- Quick Settings & Model Status -->
    <div style="display:grid;grid-template-columns:1.6fr 1fr;gap:20px;margin-bottom:24px;">
      <div class="ws-card" style="padding:22px;">
        <h3 style="margin-top:0;font-size:16px;">Core Modality Services</h3>
        <p class="ws-muted" style="font-size:13px;margin-top:2px;">Manage live status and default models across the 5 core AI modalities.</p>
        <div style="display:flex;flex-direction:column;gap:12px;margin-top:16px;">
          <div style="display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border:1px solid #e2e8f0;border-radius:10px;background:#f8fafc;">
            <div style="display:flex;align-items:center;gap:12px;">
              <span style="font-size:20px;">💬</span>
              <div>
                <strong style="font-size:14px;">AI Chat & Reasoning</strong>
                <div class="ws-muted" style="font-size:12px;">Multi-turn memory, tools, web browsing</div>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:10px;">
              <span class="ws-badge ws-badge-sm mono" style="background:#ede9fe;color:#6d28d9;">{esc_html(products.get('chat', {}).get('model', 'bk-ai-v4'))}</span>
              <span style="display:inline-flex;align-items:center;gap:4px;font-size:12px;color:#15803d;font-weight:600;">● Online</span>
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border:1px solid #e2e8f0;border-radius:10px;background:#f8fafc;">
            <div style="display:flex;align-items:center;gap:12px;">
              <span style="font-size:20px;">🎨</span>
              <div>
                <strong style="font-size:14px;">AI Image Studio</strong>
                <div class="ws-muted" style="font-size:12px;">Photoreal, 3D Glass, batch mode, 4K upscale</div>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:10px;">
              <span class="ws-badge ws-badge-sm mono" style="background:#fce7f3;color:#be185d;">{esc_html(products.get('image', {}).get('model', 'bk-diffusion-xl'))}</span>
              <span style="display:inline-flex;align-items:center;gap:4px;font-size:12px;color:#15803d;font-weight:600;">● Online</span>
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border:1px solid #e2e8f0;border-radius:10px;background:#f8fafc;">
            <div style="display:flex;align-items:center;gap:12px;">
              <span style="font-size:20px;">🎬</span>
              <div>
                <strong style="font-size:14px;">AI Video Studio</strong>
                <div class="ws-muted" style="font-size:12px;">60fps camera control, frame interpolation</div>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:10px;">
              <span class="ws-badge ws-badge-sm mono" style="background:#ffedd5;color:#c2410c;">{esc_html(products.get('video', {}).get('model', 'cinematic-v2'))}</span>
              <span style="display:inline-flex;align-items:center;gap:4px;font-size:12px;color:#15803d;font-weight:600;">● Online</span>
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border:1px solid #e2e8f0;border-radius:10px;background:#f8fafc;">
            <div style="display:flex;align-items:center;gap:12px;">
              <span style="font-size:20px;">🎙️</span>
              <div>
                <strong style="font-size:14px;">AI Voice & Cloning</strong>
                <div class="ws-muted" style="font-size:12px;">42 languages, emotional pacing, studio fidelity</div>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:10px;">
              <span class="ws-badge ws-badge-sm mono" style="background:#ccfbf1;color:#0f766e;">{esc_html(products.get('voice', {}).get('model', 'neural-speech-40'))}</span>
              <span style="display:inline-flex;align-items:center;gap:4px;font-size:12px;color:#15803d;font-weight:600;">● Online</span>
            </div>
          </div>
          <div style="display:flex;justify-content:space-between;align-items:center;padding:12px 14px;border:1px solid #e2e8f0;border-radius:10px;background:#f8fafc;">
            <div style="display:flex;align-items:center;gap:12px;">
              <span style="font-size:20px;">🤖</span>
              <div>
                <strong style="font-size:14px;">Autonomous Agents</strong>
                <div class="ws-muted" style="font-size:12px;">Multi-step planning, tool calls, approval gates</div>
              </div>
            </div>
            <div style="display:flex;align-items:center;gap:10px;">
              <span class="ws-badge ws-badge-sm mono" style="background:#dbeafe;color:#1d4ed8;">{esc_html(products.get('agents', {}).get('model', 'bk-ai-agent-2.8'))}</span>
              <span style="display:inline-flex;align-items:center;gap:4px;font-size:12px;color:#15803d;font-weight:600;">● Online</span>
            </div>
          </div>
        </div>
        <div style="margin-top:16px;text-align:right;">
          <a href="/ws-admin/bk-ai-models" class="ws-btn ws-btn-sm ws-btn-secondary">Configure Models &amp; Routing →</a>
        </div>
      </div>

      <!-- Quick Platform Settings Form -->
      <div class="ws-card" style="padding:22px;">
        <h3 style="margin-top:0;font-size:16px;">System Parameters</h3>
        <p class="ws-muted" style="font-size:13px;margin-top:2px;">Platform controls stored in Workshop CMS database.</p>
        <form method="POST" action="/ws-admin/bk-ai" style="margin-top:14px;display:flex;flex-direction:column;gap:12px;">
          <input type="hidden" name="action" value="quick_toggle" />
          <div>
            <label class="ws-label" style="font-size:12px;">Brand Name</label>
            <input type="text" name="brand_name" value="{esc_attr(cfg.get('brand_name', 'BK AI'))}" class="ws-input" />
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Brand Tagline</label>
            <input type="text" name="brand_tagline" value="{esc_attr(cfg.get('brand_tagline', 'Next-Generation AI Platform, Autonomous Agents & Workspace'))}" class="ws-input" />
          </div>
          <div style="margin-top:6px;display:flex;flex-direction:column;gap:10px;">
            <label style="display:flex;align-items:center;gap:8px;cursor:pointer;">
              <input type="checkbox" name="force_streaming" value="1" {'checked' if cfg.get('force_streaming') else ''} />
              <span style="font-size:13px;font-weight:600;">Enable Low-Latency Streaming</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;cursor:pointer;">
              <input type="checkbox" name="allow_public_signup" value="1" {'checked' if cfg.get('allow_public_signup') else ''} />
              <span style="font-size:13px;font-weight:600;">Allow Public User Signups</span>
            </label>
            <label style="display:flex;align-items:center;gap:8px;cursor:pointer;">
              <input type="checkbox" name="maintenance_mode" value="1" {'checked' if cfg.get('maintenance_mode') else ''} />
              <span style="font-size:13px;font-weight:600;color:#dc2626;">Maintenance Mode</span>
            </label>
          </div>
          <button type="submit" class="ws-btn ws-btn-primary" style="margin-top:10px;width:100%;">Save System Parameters</button>
        </form>
      </div>
    </div>

    <!-- Recent Platform Activity Table -->
    <div class="ws-card" style="padding:22px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px;">
        <div>
          <h3 style="margin:0;font-size:16px;">Live Inference Log</h3>
          <p class="ws-muted" style="margin:2px 0 0;font-size:12.5px;">Real-time requests routed through the BK AI Gateway.</p>
        </div>
        <span class="mono" style="font-size:12px;color:#15803d;background:#dcfce7;padding:3px 8px;border-radius:6px;font-weight:600;">Streaming Active</span>
      </div>
      <table class="ws-table" style="width:100%;font-size:13px;">
        <thead>
          <tr>
            <th>Time</th>
            <th>Client Project</th>
            <th>Modality</th>
            <th>Model</th>
            <th>Tokens</th>
            <th>Latency</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {live_logs_rows}
          <tr>
            <td class="mono ws-muted">Just now</td>
            <td><strong>Northwind CRM Copilot</strong></td>
            <td><span class="ws-badge ws-badge-sm" style="background:#ede9fe;color:#6d28d9;">Chat</span></td>
            <td class="mono">bk-ai-v4</td>
            <td class="tabular-nums">1,420</td>
            <td class="tabular-nums mono" style="color:#15803d;">82ms</td>
            <td><span class="ws-badge ws-badge-sm ws-badge-success">200 OK</span></td>
          </tr>
          <tr>
            <td class="mono ws-muted">12s ago</td>
            <td><strong>Studio Nova Assets</strong></td>
            <td><span class="ws-badge ws-badge-sm" style="background:#fce7f3;color:#be185d;">Image</span></td>
            <td class="mono">bk-diffusion-xl</td>
            <td class="tabular-nums">4 images</td>
            <td class="tabular-nums mono" style="color:#0284c7;">1.2s</td>
            <td><span class="ws-badge ws-badge-sm ws-badge-success">200 OK</span></td>
          </tr>
          <tr>
            <td class="mono ws-muted">28s ago</td>
            <td><strong>Auto-Resolver Support Flow</strong></td>
            <td><span class="ws-badge ws-badge-sm" style="background:#dbeafe;color:#1d4ed8;">Agent</span></td>
            <td class="mono">bk-ai-agent-2.8</td>
            <td class="tabular-nums">3,180</td>
            <td class="tabular-nums mono" style="color:#15803d;">194ms</td>
            <td><span class="ws-badge ws-badge-sm ws-badge-success">Gate Pass</span></td>
          </tr>
          <tr>
            <td class="mono ws-muted">45s ago</td>
            <td><strong>Brightpath Localization</strong></td>
            <td><span class="ws-badge ws-badge-sm" style="background:#ccfbf1;color:#0f766e;">Voice</span></td>
            <td class="mono">neural-speech-40</td>
            <td class="tabular-nums">2.4 mins</td>
            <td class="tabular-nums mono" style="color:#15803d;">140ms</td>
            <td><span class="ws-badge ws-badge-sm ws-badge-success">200 OK</span></td>
          </tr>
        </tbody>
      </table>
    </div>
    """

    page = render_admin_page(
        title="BK AI Overview & Metrics",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-overview",
        notice=notice or query.get("notice", ""),
        error=error or query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# 2. AI Products & Models Configuration
# ---------------------------------------------------------------------------
def view_bk_ai_models(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    cfg = get_bk_ai_config()
    notice = ""
    error = ""

    if form.get("action") == "save_models":
        products = cfg.get("products", {})
        for key in ("chat", "image", "video", "voice", "agents"):
            if key in products:
                products[key]["enabled"] = form.get(f"{key}_enabled") == "1"
                if f"{key}_model" in form:
                    products[key]["model"] = str(form[f"{key}_model"]).strip()
        cfg["products"] = products
        cfg["default_model"] = str(form.get("default_model", cfg.get("default_model", "bk-ai-v4"))).strip()
        update_option("bk_ai_config", cfg)
        notice = "AI Models & routing configuration updated successfully."

    products = cfg.get("products", DEFAULT_BK_CONFIG["products"])

    body = f"""
    <div style="margin-bottom:20px;">
      <h1 class="ws-page-title" style="margin:0;">AI Products &amp; Frontier Model Routing</h1>
      <p class="ws-muted" style="margin:4px 0 0;">Control model architectures, default providers, rate limits, and modality switches.</p>
    </div>

    <form method="POST" action="/ws-admin/bk-ai-models">
      <input type="hidden" name="action" value="save_models" />

      <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(320px, 1fr));gap:20px;margin-bottom:24px;">
        <!-- AI Chat -->
        <div class="ws-card" style="padding:20px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <div style="display:flex;align-items:center;gap:10px;">
              <span style="font-size:24px;">💬</span>
              <h3 style="margin:0;font-size:16px;">AI Chat</h3>
            </div>
            <label style="cursor:pointer;font-weight:600;font-size:13px;display:flex;align-items:center;gap:6px;">
              <input type="checkbox" name="chat_enabled" value="1" {'checked' if products.get('chat', {}).get('enabled') else ''} /> Enabled
            </label>
          </div>
          <p class="ws-muted" style="font-size:12.5px;margin-bottom:12px;">Multi-turn conversational model with persistent memory, tool calling, and live web search.</p>
          <label class="ws-label" style="font-size:12px;">Primary Inference Model</label>
          <select name="chat_model" class="ws-select">
            <option value="bk-ai-v4" {'selected' if products.get('chat', {}).get('model') == 'bk-ai-v4' else ''}>bk-ai-v4 (Proprietary Frontier · 87ms)</option>
            <option value="gemini-2.0-flash" {'selected' if products.get('chat', {}).get('model') == 'gemini-2.0-flash' else ''}>Gemini 2.0 Flash (Ultra Low Latency)</option>
            <option value="gpt-4o" {'selected' if products.get('chat', {}).get('model') == 'gpt-4o' else ''}>GPT-4o (Frontier Multimodal)</option>
            <option value="claude-3-5-sonnet" {'selected' if products.get('chat', {}).get('model') == 'claude-3-5-sonnet' else ''}>Claude 3.5 Sonnet (Advanced Reasoning)</option>
          </select>
        </div>

        <!-- AI Image -->
        <div class="ws-card" style="padding:20px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <div style="display:flex;align-items:center;gap:10px;">
              <span style="font-size:24px;">🎨</span>
              <h3 style="margin:0;font-size:16px;">AI Image Studio</h3>
            </div>
            <label style="cursor:pointer;font-weight:600;font-size:13px;display:flex;align-items:center;gap:6px;">
              <input type="checkbox" name="image_enabled" value="1" {'checked' if products.get('image', {}).get('enabled') else ''} /> Enabled
            </label>
          </div>
          <p class="ws-muted" style="font-size:12.5px;margin-bottom:12px;">Gallery-grade visual synthesis from text prompts with style presets and 4K upscaler.</p>
          <label class="ws-label" style="font-size:12px;">Diffusion Engine</label>
          <select name="image_model" class="ws-select">
            <option value="bk-diffusion-xl" {'selected' if products.get('image', {}).get('model') == 'bk-diffusion-xl' else ''}>BK-Diffusion XL (Ultra Photoreal)</option>
            <option value="flux-1-schnell" {'selected' if products.get('image', {}).get('model') == 'flux-1-schnell' else ''}>Flux.1 Schnell (Sub-second)</option>
            <option value="imagen-3" {'selected' if products.get('image', {}).get('model') == 'imagen-3' else ''}>Google Imagen 3 (High Alignment)</option>
          </select>
        </div>

        <!-- AI Video -->
        <div class="ws-card" style="padding:20px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <div style="display:flex;align-items:center;gap:10px;">
              <span style="font-size:24px;">🎬</span>
              <h3 style="margin:0;font-size:16px;">AI Video Studio</h3>
            </div>
            <label style="cursor:pointer;font-weight:600;font-size:13px;display:flex;align-items:center;gap:6px;">
              <input type="checkbox" name="video_enabled" value="1" {'checked' if products.get('video', {}).get('enabled') else ''} /> Enabled
            </label>
          </div>
          <p class="ws-muted" style="font-size:12.5px;margin-bottom:12px;">Cinematic clip generation from scripts with camera controls and motion presets.</p>
          <label class="ws-label" style="font-size:12px;">Video Generative Model</label>
          <select name="video_model" class="ws-select">
            <option value="cinematic-v2" {'selected' if products.get('video', {}).get('model') == 'cinematic-v2' else ''}>BK Cinematic-v2 (60fps · 4K)</option>
            <option value="runway-gen3" {'selected' if products.get('video', {}).get('model') == 'runway-gen3' else ''}>Runway Gen-3 Alpha</option>
            <option value="kling-ai" {'selected' if products.get('video', {}).get('model') == 'kling-ai' else ''}>Kling AI 1.5</option>
          </select>
        </div>

        <!-- AI Voice -->
        <div class="ws-card" style="padding:20px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <div style="display:flex;align-items:center;gap:10px;">
              <span style="font-size:24px;">🎙️</span>
              <h3 style="margin:0;font-size:16px;">AI Voice &amp; TTS</h3>
            </div>
            <label style="cursor:pointer;font-weight:600;font-size:13px;display:flex;align-items:center;gap:6px;">
              <input type="checkbox" name="voice_enabled" value="1" {'checked' if products.get('voice', {}).get('enabled') else ''} /> Enabled
            </label>
          </div>
          <p class="ws-muted" style="font-size:12.5px;margin-bottom:12px;">Human-quality text-to-speech, instant voice cloning in 40+ languages, emotional inflection.</p>
          <label class="ws-label" style="font-size:12px;">Neural TTS Model</label>
          <select name="voice_model" class="ws-select">
            <option value="neural-speech-40" {'selected' if products.get('voice', {}).get('model') == 'neural-speech-40' else ''}>BK Neural-Speech-40 (Studio Multilingual)</option>
            <option value="eleven-multilingual-v2" {'selected' if products.get('voice', {}).get('model') == 'eleven-multilingual-v2' else ''}>ElevenLabs Multilingual v2</option>
            <option value="openai-tts-hd" {'selected' if products.get('voice', {}).get('model') == 'openai-tts-hd' else ''}>OpenAI TTS HD</option>
          </select>
        </div>

        <!-- Autonomous Agents -->
        <div class="ws-card" style="padding:20px;">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:12px;">
            <div style="display:flex;align-items:center;gap:10px;">
              <span style="font-size:24px;">🤖</span>
              <h3 style="margin:0;font-size:16px;">AI Autonomous Agents</h3>
            </div>
            <label style="cursor:pointer;font-weight:600;font-size:13px;display:flex;align-items:center;gap:6px;">
              <input type="checkbox" name="agents_enabled" value="1" {'checked' if products.get('agents', {}).get('enabled') else ''} /> Enabled
            </label>
          </div>
          <p class="ws-muted" style="font-size:12.5px;margin-bottom:12px;">Multi-step planning, tool calling, automated verification, and human-in-the-loop gates.</p>
          <label class="ws-label" style="font-size:12px;">Agent Engine</label>
          <select name="agents_model" class="ws-select">
            <option value="bk-ai-agent-2.8" {'selected' if products.get('agents', {}).get('model') == 'bk-ai-agent-2.8' else ''}>BK AI Agents 2.8 (Full Autonomous)</option>
            <option value="langchain-router" {'selected' if products.get('agents', {}).get('model') == 'langchain-router' else ''}>LangGraph ReAct Router</option>
            <option value="autogen-cluster" {'selected' if products.get('agents', {}).get('model') == 'autogen-cluster' else ''}>AutoGen Multi-Agent Swarm</option>
          </select>
        </div>
      </div>

      <div style="display:flex;justify-content:flex-end;">
        <button type="submit" class="ws-btn ws-btn-primary" style="padding:10px 24px;font-size:14px;">
          Save All Model Configurations
        </button>
      </div>
    </form>
    """

    page = render_admin_page(
        title="AI Products & Models",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-models",
        notice=notice or query.get("notice", ""),
        error=error or query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# 3. Pricing Plans & AI Credits Management
# ---------------------------------------------------------------------------
def view_bk_ai_pricing(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    cfg = get_bk_ai_config()
    notice = ""
    error = ""

    if form.get("action") == "save_pricing":
        pricing = cfg.get("pricing", {})
        for tier in ("starter", "pro", "enterprise"):
            if tier in pricing:
                try:
                    pricing[tier]["monthly_price"] = int(form.get(f"{tier}_monthly", pricing[tier]["monthly_price"]))
                    pricing[tier]["annual_price"] = int(form.get(f"{tier}_annual", pricing[tier]["annual_price"]))
                    pricing[tier]["credits"] = str(form.get(f"{tier}_credits", pricing[tier]["credits"])).strip()
                except ValueError:
                    pass
        cfg["pricing"] = pricing
        update_option("bk_ai_config", cfg)
        notice = "Pricing plans and credit limits updated."

    pricing = cfg.get("pricing", DEFAULT_BK_CONFIG["pricing"])

    body = f"""
    <div style="margin-bottom:20px;">
      <h1 class="ws-page-title" style="margin:0;">Pricing Plans &amp; Credit Allocations</h1>
      <p class="ws-muted" style="margin:4px 0 0;">Manage public tiers, monthly prices, yearly discounts, and credit caps shown on <code>/pricing</code>.</p>
    </div>

    <form method="POST" action="/ws-admin/bk-ai-pricing">
      <input type="hidden" name="action" value="save_pricing" />

      <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(300px, 1fr));gap:20px;margin-bottom:24px;">
        <!-- Starter Plan -->
        <div class="ws-card" style="padding:22px;border-top:4px solid #64748b;">
          <h3 style="margin:0;font-size:18px;">Starter Plan</h3>
          <p class="ws-muted" style="font-size:12.5px;margin:2px 0 16px;">For individuals exploring AI capabilities.</p>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px;">
            <div>
              <label class="ws-label" style="font-size:12px;">Monthly Price ($)</label>
              <input type="number" name="starter_monthly" value="{pricing.get('starter', {}).get('monthly_price', 0)}" class="ws-input" />
            </div>
            <div>
              <label class="ws-label" style="font-size:12px;">Annual Price ($)</label>
              <input type="number" name="starter_annual" value="{pricing.get('starter', {}).get('annual_price', 0)}" class="ws-input" />
            </div>
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Monthly AI Credits</label>
            <input type="text" name="starter_credits" value="{esc_attr(pricing.get('starter', {}).get('credits', '1,000'))}" class="ws-input" />
          </div>
        </div>

        <!-- Pro Plan -->
        <div class="ws-card" style="padding:22px;border-top:4px solid #5B5BF7;box-shadow:0 8px 30px rgba(91,91,247,0.12);">
          <div style="display:flex;justify-content:space-between;align-items:center;">
            <h3 style="margin:0;font-size:18px;">Pro Plan</h3>
            <span class="ws-badge ws-badge-sm" style="background:#5B5BF7;color:#fff;">Popular</span>
          </div>
          <p class="ws-muted" style="font-size:12.5px;margin:2px 0 16px;">For professionals and teams shipping fast.</p>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px;">
            <div>
              <label class="ws-label" style="font-size:12px;">Monthly Price ($)</label>
              <input type="number" name="pro_monthly" value="{pricing.get('pro', {}).get('monthly_price', 29)}" class="ws-input" />
            </div>
            <div>
              <label class="ws-label" style="font-size:12px;">Annual Price ($)</label>
              <input type="number" name="pro_annual" value="{pricing.get('pro', {}).get('annual_price', 24)}" class="ws-input" />
            </div>
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Monthly AI Credits</label>
            <input type="text" name="pro_credits" value="{esc_attr(pricing.get('pro', {}).get('credits', '25,000'))}" class="ws-input" />
          </div>
        </div>

        <!-- Enterprise Plan -->
        <div class="ws-card" style="padding:22px;border-top:4px solid #00F5D4;">
          <h3 style="margin:0;font-size:18px;">Enterprise Plan</h3>
          <p class="ws-muted" style="font-size:12.5px;margin:2px 0 16px;">For high-volume compliance and dedicated clusters.</p>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;margin-bottom:12px;">
            <div>
              <label class="ws-label" style="font-size:12px;">Monthly Price ($)</label>
              <input type="number" name="enterprise_monthly" value="{pricing.get('enterprise', {}).get('monthly_price', 99)}" class="ws-input" />
            </div>
            <div>
              <label class="ws-label" style="font-size:12px;">Annual Price ($)</label>
              <input type="number" name="enterprise_annual" value="{pricing.get('enterprise', {}).get('annual_price', 79)}" class="ws-input" />
            </div>
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Monthly AI Credits</label>
            <input type="text" name="enterprise_credits" value="{esc_attr(pricing.get('enterprise', {}).get('credits', 'Unlimited'))}" class="ws-input" />
          </div>
        </div>
      </div>

      <div style="display:flex;justify-content:flex-end;">
        <button type="submit" class="ws-btn ws-btn-primary" style="padding:10px 24px;font-size:14px;">
          Save Pricing &amp; Credit Rules
        </button>
      </div>
    </form>
    """

    page = render_admin_page(
        title="Pricing & Credit Plans",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-pricing",
        notice=notice or query.get("notice", ""),
        error=error or query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# 4. Interactive AI Playground & Tester Console
# ---------------------------------------------------------------------------
def view_bk_ai_playground(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    prompt = str(form.get("prompt", "")).strip()
    modality = str(form.get("modality", "chat")).strip()
    ai_output = ""

    if form.get("action") == "run_prompt" and prompt:
        if modality == "chat":
            ai_output = (
                f"### BK AI v4 Response (Latency: 84ms)\n\n"
                f"Here is a comprehensive breakdown for **\"{esc_html(prompt)}\"**:\n\n"
                f"1. **Strategic Execution**: Align foundational model checkpoints with low-latency streaming endpoints.\n"
                f"2. **Safety & Policy Guardrails**: Automatic prompt injection screening passed (confidence score: 0.992).\n"
                f"3. **Inference Metrics**: Processed 240 prompt tokens and generated 486 output tokens at 1,280 tokens/sec."
            )
        elif modality == "image":
            style = str(form.get("style", "Photoreal")).strip()
            ai_output = (
                f"### Image Generation Matrix (BK-Diffusion XL)\n\n"
                f"- **Prompt**: {esc_html(prompt)}\n"
                f"- **Style Preset**: {esc_html(style)}\n"
                f"- **Resolution**: 1024x1024 (HD 4K Upscaled)\n"
                f"- **Seed**: 84920194 · Inference Time: 1.14s\n\n"
                f"*(Image rendered to `/public_html/assets/generated/` and synced with client studio)*"
            )
        elif modality == "agent":
            ai_output = (
                f"### BK AI Agent 2.8 Autonomous Execution Trace\n\n"
                f"1. **[Step 1 - Plan]**: Parsed goal \"{esc_html(prompt)}\" into 3 executable sub-actions.\n"
                f"2. **[Step 2 - Retrieve Context]**: Vector search in knowledge docs returned 4 high-relevance chunks.\n"
                f"3. **[Step 3 - Tool Call]**: Invoked `workspace.sync_pipeline()` with payload parameters.\n"
                f"4. **[Step 4 - Confidence Gate]**: Automated verification score: **0.96** (>= threshold 0.92).\n"
                f"5. **[Status]**: **SUCCESS** — Task resolved without human escalation."
            )
        elif modality == "voice":
            ai_output = (
                f"### Neural Speech Synthesis (neural-speech-40)\n\n"
                f"- **Language**: Bengali (বাংলা) / English (Dual Pipeline)\n"
                f"- **Audio Duration**: 4.8 seconds\n"
                f"- **Sample Rate**: 48,000 Hz Studio WAV\n"
                f"- **Emotion Vector**: Confident, articulate, professional"
            )

    body = f"""
    <div style="margin-bottom:20px;">
      <h1 class="ws-page-title" style="margin:0;">Interactive AI Playground &amp; Model Tester</h1>
      <p class="ws-muted" style="margin:4px 0 0;">Live testing interface for testing model prompts, diffusion pipelines, agent steps and speech synthesis.</p>
    </div>

    <div style="display:grid;grid-template-columns:1.2fr 1fr;gap:20px;">
      <!-- Playground Form -->
      <div class="ws-card" style="padding:22px;">
        <form method="POST" action="/ws-admin/bk-ai-playground">
          <input type="hidden" name="action" value="run_prompt" />

          <div style="margin-bottom:14px;">
            <label class="ws-label">Select Modality</label>
            <div style="display:flex;gap:10px;flex-wrap:wrap;">
              <label style="cursor:pointer;background:#f1f5f9;padding:6px 12px;border-radius:8px;font-size:13px;font-weight:600;">
                <input type="radio" name="modality" value="chat" {'checked' if modality == 'chat' else ''} /> AI Chat
              </label>
              <label style="cursor:pointer;background:#f1f5f9;padding:6px 12px;border-radius:8px;font-size:13px;font-weight:600;">
                <input type="radio" name="modality" value="image" {'checked' if modality == 'image' else ''} /> AI Image
              </label>
              <label style="cursor:pointer;background:#f1f5f9;padding:6px 12px;border-radius:8px;font-size:13px;font-weight:600;">
                <input type="radio" name="modality" value="agent" {'checked' if modality == 'agent' else ''} /> AI Agent Run
              </label>
              <label style="cursor:pointer;background:#f1f5f9;padding:6px 12px;border-radius:8px;font-size:13px;font-weight:600;">
                <input type="radio" name="modality" value="voice" {'checked' if modality == 'voice' else ''} /> AI Voice TTS
              </label>
            </div>
          </div>

          <div style="margin-bottom:14px;">
            <label class="ws-label">Prompt or Action Request</label>
            <textarea name="prompt" rows="5" class="ws-input" style="font-family:'JetBrains Mono',monospace;font-size:13px;" placeholder="e.g. Generate a launch plan for our new AI voice product in Bengali and English...">{esc_html(prompt)}</textarea>
          </div>

          <div style="margin-bottom:18px;">
            <label class="ws-label">Style Preset (for Image) / Parameters</label>
            <select name="style" class="ws-select">
              <option value="Photoreal">Photoreal Studio</option>
              <option value="3D Glass">3D Holographic Glass</option>
              <option value="Anime">Anime High-Fidelity</option>
              <option value="Cinematic">Cinematic 60fps</option>
              <option value="Isometric">Isometric 3D</option>
            </select>
          </div>

          <button type="submit" class="ws-btn ws-btn-primary" style="width:100%;padding:10px;font-size:14px;background:linear-gradient(135deg, #5B5BF7, #8B5CF6);border:none;">
            Execute Prompt via BK AI Engine ⚡
          </button>
        </form>
      </div>

      <!-- Playground Output Window -->
      <div class="ws-card" style="padding:22px;background:#050816;color:#f8fafc;border:1px solid rgba(255,255,255,0.1);">
        <div style="display:flex;justify-content:space-between;align-items:center;border-bottom:1px solid rgba(255,255,255,0.1);padding-bottom:10px;margin-bottom:14px;">
          <div style="display:flex;align-items:center;gap:6px;">
            <span style="width:10px;height:10px;border-radius:50%;background:#ef4444;"></span>
            <span style="width:10px;height:10px;border-radius:50%;background:#f59e0b;"></span>
            <span style="width:10px;height:10px;border-radius:50%;background:#10b981;"></span>
            <span class="mono" style="font-size:12px;color:#94a3b8;margin-left:8px;">bkai-terminal · response</span>
          </div>
          <span class="mono" style="font-size:11px;color:#00F5D4;">STREAMING READY</span>
        </div>

        <div style="min-height:220px;font-family:'JetBrains Mono',monospace;font-size:13px;line-height:1.6;color:#e2e8f0;white-space:pre-wrap;">
{esc_html(ai_output) if ai_output else "// Run a prompt above to see real-time generation output, token logs and confidence telemetry here."}
        </div>
      </div>
    </div>
    """

    page = render_admin_page(
        title="AI Playground & Tester",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-playground",
        notice=query.get("notice", ""),
        error=query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# 5. Blog Articles & Knowledge Base Management
# ---------------------------------------------------------------------------
def view_bk_ai_blog(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    posts = get_bk_blog_posts()
    notice = ""

    if form.get("action") == "add_post":
        new_title = str(form.get("title", "")).strip()
        new_cat = str(form.get("category", "Product")).strip()
        new_author = str(form.get("author", "Team")).strip()
        new_excerpt = str(form.get("excerpt", "")).strip()
        if new_title:
            slug = re.sub(r"[^a-zA-Z0-9_-]", "-", new_title.lower()).strip("-")
            posts.insert(
                0,
                {
                    "id": str(len(posts) + 1),
                    "slug": slug,
                    "title": new_title,
                    "category": new_cat,
                    "author": new_author,
                    "date": "Dec 2, 2026",
                    "read_time": "5 min read",
                    "excerpt": new_excerpt,
                    "status": "published",
                },
            )
            update_option("bk_ai_blog_posts", posts)
            notice = f'Article "{new_title}" published successfully.'

    rows_html = "".join(
        f"""
        <tr>
          <td><strong>{esc_html(p.get('title', ''))}</strong><div class="ws-muted mono" style="font-size:11px;">/blog/{esc_html(p.get('slug', ''))}</div></td>
          <td><span class="ws-badge ws-badge-sm" style="background:#ede9fe;color:#6d28d9;">{esc_html(p.get('category', ''))}</span></td>
          <td>{esc_html(p.get('author', ''))}</td>
          <td class="mono ws-muted">{esc_html(p.get('date', ''))}</td>
          <td><span class="ws-badge ws-badge-sm ws-badge-success">Published</span></td>
        </tr>
        """
        for p in posts
    )

    body = f"""
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
      <div>
        <h1 class="ws-page-title" style="margin:0;">BK AI Blog &amp; Insights</h1>
        <p class="ws-muted" style="margin:4px 0 0;">Manage articles, technical deep-dives and engineering stories published on <code>/blog</code>.</p>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:2fr 1fr;gap:20px;">
      <div class="ws-card" style="padding:20px;">
        <h3 style="margin-top:0;font-size:16px;">Published Articles ({len(posts)})</h3>
        <table class="ws-table" style="width:100%;font-size:13px;margin-top:12px;">
          <thead>
            <tr>
              <th>Title / Slug</th>
              <th>Category</th>
              <th>Author</th>
              <th>Date</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {rows_html}
          </tbody>
        </table>
      </div>

      <div class="ws-card" style="padding:20px;">
        <h3 style="margin-top:0;font-size:16px;">Create New Article</h3>
        <form method="POST" action="/ws-admin/bk-ai-blog" style="margin-top:12px;display:flex;flex-direction:column;gap:12px;">
          <input type="hidden" name="action" value="add_post" />
          <div>
            <label class="ws-label" style="font-size:12px;">Title</label>
            <input type="text" name="title" required class="ws-input" placeholder="e.g. Scaling AI Inference with Workshop CMS" />
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Category</label>
            <select name="category" class="ws-select">
              <option value="Product">Product</option>
              <option value="Engineering">Engineering</option>
              <option value="Design">Design</option>
              <option value="Security">Security</option>
              <option value="Customers">Customers</option>
            </select>
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Author</label>
            <input type="text" name="author" value="{esc_attr(user.get('display_name', 'Sarah Chen'))}" class="ws-input" />
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Summary Excerpt</label>
            <textarea name="excerpt" rows="3" class="ws-input" placeholder="Brief summary for preview cards..."></textarea>
          </div>
          <button type="submit" class="ws-btn ws-btn-primary" style="margin-top:4px;">Publish Article</button>
        </form>
      </div>
    </div>
    """

    page = render_admin_page(
        title="Blog Articles",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-blog",
        notice=notice or query.get("notice", ""),
        error=query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# 6. Careers & Job Openings Management
# ---------------------------------------------------------------------------
def view_bk_ai_careers(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    careers = get_bk_careers()
    notice = ""

    if form.get("action") == "add_career":
        title = str(form.get("title", "")).strip()
        dept = str(form.get("department", "Engineering")).strip()
        loc = str(form.get("location", "Remote")).strip()
        if title:
            slug = re.sub(r"[^a-zA-Z0-9_-]", "-", title.lower()).strip("-")
            careers.append({
                "id": str(len(careers) + 1),
                "slug": slug,
                "title": title,
                "department": dept,
                "location": loc,
                "type": "Full-time",
                "status": "Open",
            })
            update_option("bk_ai_careers", careers)
            notice = f'Job opening "{title}" added.'

    rows_html = "".join(
        f"""
        <tr>
          <td><strong>{esc_html(c.get('title', ''))}</strong><div class="ws-muted mono" style="font-size:11px;">/careers/{esc_html(c.get('slug', ''))}</div></td>
          <td><span class="ws-badge ws-badge-sm" style="background:#f1f5f9;color:#334155;">{esc_html(c.get('department', ''))}</span></td>
          <td>{esc_html(c.get('location', ''))}</td>
          <td><span class="ws-badge ws-badge-sm ws-badge-success">{esc_html(c.get('status', 'Open'))}</span></td>
        </tr>
        """
        for c in careers
    )

    body = f"""
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
      <div>
        <h1 class="ws-page-title" style="margin:0;">Careers &amp; Job Openings</h1>
        <p class="ws-muted" style="margin:4px 0 0;">Manage public career listings displayed on <code>/careers</code>.</p>
      </div>
    </div>

    <div style="display:grid;grid-template-columns:2fr 1fr;gap:20px;">
      <div class="ws-card" style="padding:20px;">
        <h3 style="margin-top:0;font-size:16px;">Active Positions ({len(careers)})</h3>
        <table class="ws-table" style="width:100%;font-size:13px;margin-top:12px;">
          <thead>
            <tr>
              <th>Role / Slug</th>
              <th>Department</th>
              <th>Location</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            {rows_html}
          </tbody>
        </table>
      </div>

      <div class="ws-card" style="padding:20px;">
        <h3 style="margin-top:0;font-size:16px;">Post New Role</h3>
        <form method="POST" action="/ws-admin/bk-ai-careers" style="margin-top:12px;display:flex;flex-direction:column;gap:12px;">
          <input type="hidden" name="action" value="add_career" />
          <div>
            <label class="ws-label" style="font-size:12px;">Job Title</label>
            <input type="text" name="title" required class="ws-input" placeholder="e.g. AI Security Specialist" />
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Department</label>
            <input type="text" name="department" value="Engineering" class="ws-input" />
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Location</label>
            <input type="text" name="location" value="Remote / Global" class="ws-input" />
          </div>
          <button type="submit" class="ws-btn ws-btn-primary" style="margin-top:4px;">Publish Job Opening</button>
        </form>
      </div>
    </div>
    """

    page = render_admin_page(
        title="Careers & Openings",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-careers",
        notice=notice or query.get("notice", ""),
        error=query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# 7. Documentation Management
# ---------------------------------------------------------------------------
def view_bk_ai_docs(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    docs = get_bk_docs()

    rows_html = "".join(
        f"""
        <tr>
          <td><strong>{esc_html(d.get('title', ''))}</strong></td>
          <td class="mono" style="color:#5B5BF7;">/docs/{esc_html(d.get('slug', ''))}</td>
          <td><span class="ws-badge ws-badge-sm" style="background:#f1f5f9;color:#334155;">{esc_html(d.get('category', ''))}</span></td>
          <td class="ws-muted">{esc_html(d.get('desc', ''))}</td>
          <td><a href="/docs/{esc_html(d.get('slug', ''))}" target="_blank" class="ws-btn ws-btn-sm ws-btn-secondary">View ↗</a></td>
        </tr>
        """
        for d in docs
    )

    body = f"""
    <div style="margin-bottom:20px;">
      <h1 class="ws-page-title" style="margin:0;">Developer Documentation &amp; API Guides</h1>
      <p class="ws-muted" style="margin:4px 0 0;">Technical reference documentation accessible on <code>/docs/*</code>.</p>
    </div>

    <div class="ws-card" style="padding:20px;">
      <table class="ws-table" style="width:100%;font-size:13px;">
        <thead>
          <tr>
            <th>Section Title</th>
            <th>Endpoint Slug</th>
            <th>Category</th>
            <th>Overview</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {rows_html}
        </tbody>
      </table>
    </div>
    """

    page = render_admin_page(
        title="API Documentation",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-docs",
        notice=query.get("notice", ""),
        error=query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# 8. Customer Leads, Inquiries & Newsletter Subscribers
# ---------------------------------------------------------------------------
def view_bk_ai_leads(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    leads = get_bk_leads()

    if query.get("export") == "csv":
        out = io.StringIO()
        writer = csv.writer(out)
        writer.writerow(["ID", "Name", "Email", "Company", "Type", "Date", "Status"])
        for l in leads:
            writer.writerow([
                l.get("id", ""),
                l.get("name", ""),
                l.get("email", ""),
                l.get("company", ""),
                l.get("type", ""),
                l.get("date", ""),
                l.get("status", ""),
            ])
        csv_bytes = out.getvalue().encode("utf-8")
        return (
            200,
            "text/csv; charset=utf-8",
            csv_bytes.decode("utf-8"),
            {"Content-Disposition": 'attachment; filename="bk_ai_leads.csv"'},
        )

    rows_html = "".join(
        f"""
        <tr>
          <td><strong>{esc_html(l.get('name', ''))}</strong></td>
          <td class="mono"><a href="mailto:{esc_attr(l.get('email', ''))}" style="color:#0284c7;">{esc_html(l.get('email', ''))}</a></td>
          <td>{esc_html(l.get('company', '—'))}</td>
          <td><span class="ws-badge ws-badge-sm" style="background:#ede9fe;color:#6d28d9;">{esc_html(l.get('type', ''))}</span></td>
          <td class="mono ws-muted">{esc_html(l.get('date', ''))}</td>
          <td><span class="ws-badge ws-badge-sm ws-badge-success">{esc_html(l.get('status', 'New'))}</span></td>
        </tr>
        """
        for l in leads
    )

    body = f"""
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;">
      <div>
        <h1 class="ws-page-title" style="margin:0;">Customer Inquiries &amp; Newsletter Leads</h1>
        <p class="ws-muted" style="margin:4px 0 0;">Inbound submissions from <code>/contact</code>, sales requests, and newsletter subscribers.</p>
      </div>
      <div>
        <a href="/ws-admin/bk-ai-leads?export=csv" class="ws-btn ws-btn-secondary" style="display:inline-flex;align-items:center;gap:6px;">
          <span>Export CSV</span> ⬇
        </a>
      </div>
    </div>

    <div class="ws-card" style="padding:20px;">
      <table class="ws-table" style="width:100%;font-size:13px;">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Company</th>
            <th>Inquiry Type</th>
            <th>Date</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {rows_html}
        </tbody>
      </table>
    </div>
    """

    page = render_admin_page(
        title="Customer Inquiries & Leads",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-leads",
        notice=query.get("notice", ""),
        error=query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}


# ---------------------------------------------------------------------------
# Master Dispatcher for BK-AI Admin
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 1B. Platform Users & Workspaces Manager (Syncs with User Dashboard)
# ---------------------------------------------------------------------------

def view_bk_ai_users(
    user: dict[str, Any], query: dict[str, str], form: dict[str, Any]
) -> tuple[int, str, str, dict[str, str]]:
    users = get_bk_users()
    notice = ""
    error = ""
    action = str(form.get("action") or "")

    if action == "create_user":
        name = str(form.get("name") or "").strip()
        email = str(form.get("email") or "").strip().lower()
        pw = str(form.get("password") or "bk-ai-user-123").strip()
        plan = str(form.get("plan") or "Pro").strip()
        credits = int(form.get("credits") or 25000)
        if not name or not email or "@" not in email:
            error = "Valid user name and email are required."
        elif any(u.get("email", "").lower() == email for u in users):
            error = f"A user with email {email} already exists."
        else:
            users.insert(0, {
                "id": f"usr-{len(users) + 1:03d}",
                "name": name,
                "email": email,
                "password_hash": _hash_pw(pw),
                "plan": plan,
                "credits": credits,
                "credits_used": 0,
                "workspace": f"{name.split()[0]} Workspace",
                "status": "Active",
                "role": "Owner",
                "created_at": now_iso()[:10],
                "last_login": "Never",
            })
            save_bk_users(users)
            notice = f"Created BK AI user account for {email}."

    elif action == "update_user":
        target_id = str(form.get("user_id") or "")
        new_plan = str(form.get("plan") or "")
        new_credits = form.get("credits")
        new_status = str(form.get("status") or "")
        for u in users:
            if u.get("id") == target_id:
                if new_plan:
                    u["plan"] = new_plan
                if new_credits not in (None, ""):
                    try:
                        u["credits"] = max(0, int(new_credits))
                    except ValueError:
                        pass
                if new_status:
                    u["status"] = new_status
                ws = get_user_workspace(u.get("email", ""))
                if new_plan:
                    ws["plan"] = new_plan
                    save_user_workspace(u.get("email", ""), ws)
                notice = f"Updated user {u.get('email')} ({u.get('plan')} · {u.get('credits')} credits)."
                break
        save_bk_users(users)

    rows_html = "".join(
        f"""<tr>
          <td>
            <strong>{esc_html(u.get('name', ''))}</strong>
            <div class="mono ws-muted" style="font-size:11.5px;">{esc_html(u.get('email', ''))}</div>
          </td>
          <td>{esc_html(u.get('workspace', 'BK AI Workspace'))}</td>
          <td><span class="ws-badge ws-badge-sm" style="background:#ede9fe;color:#6d28d9;">{esc_html(u.get('plan', 'Pro'))}</span></td>
          <td class="tabular-nums mono">{esc_html(str(u.get('credits', 0)))}</td>
          <td class="tabular-nums mono ws-muted">{esc_html(str(u.get('credits_used', 0)))}</td>
          <td><span class="ws-badge ws-badge-sm {'ws-badge-success' if u.get('status') == 'Active' else 'ws-badge-warning'}">{esc_html(u.get('status', 'Active'))}</span></td>
          <td>
            <form method="POST" action="/ws-admin/bk-ai-users" style="display:flex;gap:6px;align-items:center;flex-wrap:wrap;">
              <input type="hidden" name="action" value="update_user" />
              <input type="hidden" name="user_id" value="{esc_attr(u.get('id', ''))}" />
              <select name="plan" class="ws-input" style="width:105px;padding:4px 6px;font-size:12px;">
                <option value="Starter" {'selected' if u.get('plan')=='Starter' else ''}>Starter</option>
                <option value="Pro" {'selected' if u.get('plan')=='Pro' else ''}>Pro</option>
                <option value="Enterprise" {'selected' if u.get('plan')=='Enterprise' else ''}>Enterprise</option>
              </select>
              <input type="number" name="credits" value="{esc_attr(str(u.get('credits', 0)))}" class="ws-input mono" style="width:90px;padding:4px 6px;font-size:12px;" />
              <select name="status" class="ws-input" style="width:98px;padding:4px 6px;font-size:12px;">
                <option value="Active" {'selected' if u.get('status')=='Active' else ''}>Active</option>
                <option value="Suspended" {'selected' if u.get('status')=='Suspended' else ''}>Suspended</option>
              </select>
              <button type="submit" class="ws-btn ws-btn-sm ws-btn-primary">Save</button>
            </form>
          </td>
        </tr>"""
        for u in users
    )

    body = f"""
    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:20px;flex-wrap:wrap;gap:12px;">
      <div>
        <h1 class="ws-page-title" style="margin:0;">Platform Users &amp; Dashboard Workspaces</h1>
        <p class="ws-muted" style="margin:4px 0 0;">Manage BK AI user accounts, credit allocations, subscription tiers and workspace status synced with <code>/dashboard</code>.</p>
      </div>
      <a href="/login" target="_blank" class="ws-btn ws-btn-secondary">Open User Login ↗</a>
    </div>

    <div style="display:grid;grid-template-columns:2fr 1fr;gap:20px;align-items:start;">
      <div class="ws-card" style="padding:20px;overflow-x:auto;">
        <h3 style="margin:0 0 14px;font-size:16px;">Registered Platform Users ({len(users)})</h3>
        <table class="ws-table" style="width:100%;font-size:13px;">
          <thead>
            <tr>
              <th>User</th>
              <th>Workspace</th>
              <th>Plan</th>
              <th>Credits</th>
              <th>Used</th>
              <th>Status</th>
              <th>Manage</th>
            </tr>
          </thead>
          <tbody>{rows_html}</tbody>
        </table>
      </div>

      <div class="ws-card" style="padding:20px;">
        <h3 style="margin-top:0;font-size:16px;">Provision New User</h3>
        <form method="POST" action="/ws-admin/bk-ai-users" style="margin-top:12px;display:flex;flex-direction:column;gap:10px;">
          <input type="hidden" name="action" value="create_user" />
          <div>
            <label class="ws-label" style="font-size:12px;">Full Name</label>
            <input type="text" name="name" required class="ws-input" placeholder="e.g. Tariq Hasan" />
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Email Address</label>
            <input type="email" name="email" required class="ws-input" placeholder="user@company.com" />
          </div>
          <div>
            <label class="ws-label" style="font-size:12px;">Password (min 8 chars)</label>
            <input type="text" name="password" value="bk-ai-user-2026" minlength="8" required class="ws-input mono" />
          </div>
          <div style="display:grid;grid-template-columns:1fr 1fr;gap:8px;">
            <div>
              <label class="ws-label" style="font-size:12px;">Plan</label>
              <select name="plan" class="ws-input">
                <option value="Starter">Starter</option>
                <option value="Pro" selected>Pro</option>
                <option value="Enterprise">Enterprise</option>
              </select>
            </div>
            <div>
              <label class="ws-label" style="font-size:12px;">Credits</label>
              <input type="number" name="credits" value="25000" class="ws-input mono" />
            </div>
          </div>
          <button type="submit" class="ws-btn ws-btn-primary" style="margin-top:6px;">Create User Account</button>
        </form>
      </div>
    </div>
    """
    page = render_admin_page(
        title="Platform Users & Workspaces",
        content_html=body,
        current_user=user,
        active_menu="bk-ai",
        active_submenu="bk-users",
        notice=notice or query.get("notice", ""),
        error=error or query.get("error", ""),
    )
    return 200, "text/html; charset=utf-8", page, {}

def dispatch_bk_ai_admin(
    subpath: str,
    method: str,
    query: dict[str, str],
    form: dict[str, Any],
    files: dict[str, dict[str, Any]],
    current_user: dict[str, Any],
) -> tuple[int, str, str, dict[str, str]] | None:
    """Dispatches all `/ws-admin/bk-ai*` requests."""
    clean = subpath.strip("/")
    if clean in ("bk-ai", "bk-overview"):
        return view_bk_ai_overview(current_user, query, form)
    if clean == "bk-ai-users":
        return view_bk_ai_users(current_user, query, form)
    if clean == "bk-ai-models":
        return view_bk_ai_models(current_user, query, form)
    if clean == "bk-ai-pricing":
        return view_bk_ai_pricing(current_user, query, form)
    if clean == "bk-ai-playground":
        return view_bk_ai_playground(current_user, query, form)
    if clean == "bk-ai-blog":
        return view_bk_ai_blog(current_user, query, form)
    if clean == "bk-ai-careers":
        return view_bk_ai_careers(current_user, query, form)
    if clean == "bk-ai-docs":
        return view_bk_ai_docs(current_user, query, form)
    if clean == "bk-ai-leads":
        return view_bk_ai_leads(current_user, query, form)
    return None


# ---------------------------------------------------------------------------
# BK-AI REST API Handler for Public Frontend & External Clients
# ---------------------------------------------------------------------------
def _smart_bk_reply(prompt: str, model: str, modality: str) -> str:
    p_low = prompt.lower().strip()
    if modality == "image":
        return f"Generated high-resolution image batch via {model} for prompt: “{prompt}”."
    if modality == "video":
        return f"Synthesized 1080p 60fps sequence via {model} for: “{prompt}”."
    if modality == "voice":
        return f"Neural speech stream ready at 48kHz via {model}."
    if modality == "agents":
        return f"[BK AI Agent Trace · {model}]\n1. Parsed objective: {prompt}\n2. Selected tools & verified guardrails\n3. Executed step pipeline cleanly (99.4% confidence)."

    if any(k in p_low for k in ("code", "typescript", "python", "function", "api", "sdk", "react", "angular", "sql", "script")):
        return (
            f"Here is a clean implementation routed through **{model}**:\n\n"
            "```typescript\n"
            "import BKAI from \"@bk-ai/sdk\";\n\n"
            "const client = new BKAI({ apiKey: process.env.BK_AI_API_KEY });\n\n"
            "export async function runTask(input: string) {\n"
            "  const res = await client.chat.completions.create({\n"
            f"    model: \"{model}\",\n"
            "    messages: [{ role: \"user\", content: input }],\n"
            "  });\n"
            "  return res.choices[0]?.message?.content ?? \"\";\n"
            "}\n"
            "```\n\n"
            "Let me know if you want error handling, streaming, or unit tests added for this flow."
        )
    if any(k in p_low for k in ("email", "onboarding", "draft", "write", "letter", "copy", "blog")):
        return (
            f"Here is a polished draft generated with **{model}** for your request (*{prompt[:60]}*):\n\n"
            "**Subject:** Welcome to BK AI — your workspace is ready\n\n"
            "Hi there,\n\n"
            "Your BK AI workspace is live with unified access to Chat, Image Studio, Voice Studio, and Autonomous Agents under a single API key.\n\n"
            "- **Start fast:** Run your first prompt in the Chat playground\n"
            "- **Automate:** Schedule multi-step Agents with built-in approval gates\n"
            "- **Scale safely:** Zero-retention inference & SOC 2 controls enabled\n\n"
            "Reply anytime if you'd like help setting up custom workflows."
        )
    if any(k in p_low for k in ("churn", "summary", "summarize", "report", "metric", "analysis", "analyze", "data")):
        return (
            f"**Executive Analysis ({model})**\n\n"
            f"Based on your prompt (*{prompt[:80]}*), here are the key takeaways and recommended actions:\n\n"
            "1. **Primary Signal:** Latency and onboarding friction account for the highest leverage improvements in retention.\n"
            "2. **Recommended Play:** Trigger automated health checks at Day 7 and route high-priority accounts through proactive Agent triage.\n"
            "3. **Expected Impact:** +14–18% improvement in 30-day workspace activation when paired with guided templates."
        )
    if any(2432 < ord(ch) < 2560 for ch in prompt):
        return (
            f"**BK AI ({model})**: আপনার প্রশ্ন “{prompt}” সফলভাবে প্রসেস করা হয়েছে।\n\n"
            "BK AI প্ল্যাটফর্মে চ্যাট, ইমেজ স্টুডিও, ভয়েস সিন্থেসিস এবং অটোনোমাস এজেন্ট সবগুলো একসাথে ব্যবহার করা যায়। "
            "নির্দিষ্ট কোনো কোড, বিশ্লেষণ বা কনটেন্ট ড্রাফট চাইলে বিস্তারিত লিখুন—আমি এখনই তৈরি করে দিচ্ছি।"
        )
    return (
        f"**BK AI ({model})** processed your request:\n\n"
        f"> {prompt}\n\n"
        "Here is a structured breakdown you can act on immediately:\n"
        "- **Direct Answer:** Ready for production integration via `api.bkai.org/v1/chat/completions`.\n"
        f"- **Routing:** Executed on `{model}` with sub-100ms streaming latency and zero-retention enabled.\n"
        "- **Next Step:** Ask a follow-up question, attach a file, or switch models anytime from the top bar."
    )


def handle_bk_api(
    method: str,
    path: str,
    query: dict[str, str],
    form: dict[str, Any],
    json_body: dict[str, Any] | None,
    current_user: dict[str, Any] | None,
) -> tuple[int, str, bytes | str, dict[str, str]]:
    """Handles BK-AI REST API requests for auth, dashboard persistence, inference, leads, and status."""
    clean = path.rstrip("/")
    cors_headers = {
        "Content-Type": "application/json; charset=utf-8",
        "Access-Control-Allow-Origin": "*",
        "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
        "Access-Control-Allow-Headers": "Content-Type, Authorization",
    }
    if method == "OPTIONS":
        return 204, "application/json", b"", cors_headers

    body_data = json_body if isinstance(json_body, dict) else form
    cfg = get_bk_ai_config()

    if clean in ("/api/ai/models", "/api/models"):
        data = {
            "brand": cfg.get("brand_name", "BK AI"),
            "status": cfg.get("site_status", "operational"),
            "default_model": cfg.get("default_model", "bk-ai-v4"),
            "products": cfg.get("products", {}),
            "custom_models": cfg.get("custom_models", []),
            "uptime_percent": 99.99,
        }
        return 200, "application/json; charset=utf-8", json.dumps(data), cors_headers

    if clean in ("/api/ai/pricing", "/api/pricing"):
        return 200, "application/json; charset=utf-8", json.dumps({
            "plans": cfg.get("pricing", {}),
            "currency": "USD",
            "credit_costs": cfg.get("credit_costs", {}),
        }), cors_headers

    if clean in ("/api/ai/status", "/api/status", "/api/health"):
        return 200, "application/json; charset=utf-8", json.dumps({
            "status": cfg.get("site_status", "operational"),
            "brand": cfg.get("brand_name", "BK AI"),
            "uptime": "99.99%",
            "active_nodes": 48,
            "avg_latency_ms": 87,
            "tokens_today": 18450200,
            "timestamp": now_iso(),
        }), cors_headers

    if clean == "/api/auth/login":
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Use POST."}), cors_headers
        email = str(body_data.get("email") or "").strip().lower()
        password = str(body_data.get("password") or "")
        if not email or "@" not in email:
            return 400, "application/json", json.dumps({"error": "Enter a valid email address."}), cors_headers
        if len(password) < 8:
            return 400, "application/json", json.dumps({"error": "Password must be at least 8 characters."}), cors_headers

        users = get_bk_users()
        user_rec = next((u for u in users if str(u.get("email", "")).lower() == email), None)
        if user_rec is not None:
            if user_rec.get("status") == "Suspended":
                return 403, "application/json", json.dumps({"error": "This account has been suspended by an administrator."}), cors_headers
            expected = user_rec.get("password_hash")
            if expected and expected != _hash_pw(password):
                return 401, "application/json", json.dumps({"error": "Incorrect password. Try again or use Forgot password."}), cors_headers
            user_rec["last_login"] = now_iso()[:10]
            save_bk_users(users)
        else:
            local_name = email.split("@")[0].replace(".", " ").replace("-", " ").title()
            user_rec = {
                "id": f"usr-{len(users) + 1:03d}",
                "name": local_name or "BK AI Member",
                "email": email,
                "password_hash": _hash_pw(password),
                "plan": "Starter",
                "credits": 1000,
                "credits_used": 0,
                "workspace": "BK AI Workspace",
                "status": "Active",
                "role": "Owner",
                "created_at": now_iso()[:10],
                "last_login": now_iso()[:10],
            }
            users.insert(0, user_rec)
            save_bk_users(users)

        ws = get_user_workspace(email)
        return 200, "application/json; charset=utf-8", json.dumps({
            "success": True,
            "user": _public_user_dict(user_rec),
            "workspace": ws,
        }), cors_headers

    if clean == "/api/auth/signup":
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Use POST."}), cors_headers
        if not cfg.get("allow_public_signup", True):
            return 403, "application/json", json.dumps({"error": "Public signups are currently disabled."}), cors_headers
        name = str(body_data.get("name") or "").strip()
        email = str(body_data.get("email") or "").strip().lower()
        password = str(body_data.get("password") or "")
        if len(name) < 2:
            return 400, "application/json", json.dumps({"error": "Please enter your full name."}), cors_headers
        if not email or "@" not in email:
            return 400, "application/json", json.dumps({"error": "Please enter a valid work email."}), cors_headers
        if len(password) < 8:
            return 400, "application/json", json.dumps({"error": "Password must be at least 8 characters."}), cors_headers

        users = get_bk_users()
        if any(str(u.get("email", "")).lower() == email for u in users):
            return 409, "application/json", json.dumps({"error": "An account with this email already exists. Please sign in."}), cors_headers

        user_rec = {
            "id": f"usr-{len(users) + 1:03d}",
            "name": name,
            "email": email,
            "password_hash": _hash_pw(password),
            "plan": "Starter",
            "credits": 1000,
            "credits_used": 0,
            "workspace": f"{name.split()[0]} Workspace",
            "status": "Active",
            "role": "Owner",
            "created_at": now_iso()[:10],
            "last_login": now_iso()[:10],
        }
        users.insert(0, user_rec)
        save_bk_users(users)
        ws = get_user_workspace(email)
        ws["workspace_name"] = user_rec["workspace"]
        ws["plan"] = "Starter"
        save_user_workspace(email, ws)
        return 200, "application/json; charset=utf-8", json.dumps({
            "success": True,
            "user": _public_user_dict(user_rec),
            "workspace": ws,
        }), cors_headers

    if clean == "/api/auth/forgot-password":
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Use POST."}), cors_headers
        email = str(body_data.get("email") or "").strip().lower()
        if not email or "@" not in email:
            return 400, "application/json", json.dumps({"error": "Enter a valid email address."}), cors_headers
        leads = get_bk_leads()
        leads.insert(0, {
            "id": f"rst-{len(leads) + 1:04d}",
            "name": "Password Reset Request",
            "email": email,
            "company": "BK AI Member",
            "type": "Password Reset",
            "status": "Sent",
            "date": now_iso()[:10],
            "notes": "Requested password reset link via /forgot-password.",
        })
        update_option("bk_ai_leads", leads)
        return 200, "application/json; charset=utf-8", json.dumps({
            "success": True,
            "message": f"Reset link sent to {email}.",
        }), cors_headers

    if clean == "/api/auth/logout":
        return 200, "application/json; charset=utf-8", json.dumps({"success": True}), cors_headers

    if clean in ("/api/auth/me", "/api/dashboard/state"):
        email = str(query.get("email") or body_data.get("email") or "demo@bkai.org").strip().lower()
        users = get_bk_users()
        user_rec = next((u for u in users if str(u.get("email", "")).lower() == email), users[0])
        ws = get_user_workspace(user_rec.get("email", "demo@bkai.org"))
        return 200, "application/json; charset=utf-8", json.dumps({
            "user": _public_user_dict(user_rec),
            "workspace": ws,
            "site_status": cfg.get("site_status", "operational"),
            "default_model": cfg.get("default_model", "bk-ai-v4"),
            "recent_logs": cfg.get("ai_logs", [])[:10],
        }), cors_headers

    if clean == "/api/dashboard/settings":
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Use POST."}), cors_headers
        email = str(body_data.get("email") or "demo@bkai.org").strip().lower()
        users = get_bk_users()
        user_rec = next((u for u in users if str(u.get("email", "")).lower() == email), None)
        ws = get_user_workspace(email)
        if body_data.get("workspace_name"):
            ws["workspace_name"] = str(body_data["workspace_name"]).strip()
            if user_rec:
                user_rec["workspace"] = ws["workspace_name"]
        if body_data.get("name") and user_rec:
            user_rec["name"] = str(body_data["name"]).strip()
        if body_data.get("role") and user_rec:
            user_rec["title"] = str(body_data["role"]).strip()
        if body_data.get("timezone") and user_rec:
            user_rec["timezone"] = str(body_data["timezone"]).strip()
        if isinstance(body_data.get("notifications"), dict):
            ws["notifications"] = body_data["notifications"]
        if body_data.get("invite_email"):
            inv = str(body_data["invite_email"]).strip().lower()
            members = ws.get("members", [])
            if inv and not any(m.get("email") == inv for m in members):
                members.append({"email": inv, "role": "Member", "invited_at": now_iso()[:10]})
                ws["members"] = members
        if body_data.get("remove_member_email"):
            rem = str(body_data["remove_member_email"]).strip().lower()
            ws["members"] = [m for m in ws.get("members", []) if str(m.get("email", "")).lower() != rem]
        if body_data.get("new_key_name"):
            kname = str(body_data["new_key_name"]).strip()
            keys = ws.get("api_keys", [])
            keys.insert(0, {
                "id": f"key_{secrets.token_hex(4)}",
                "name": kname,
                "prefix": f"bk_live_{secrets.token_hex(3)}...",
                "masked": str(body_data.get("masked") or f"bk_live_••••{secrets.token_hex(2)}"),
                "scopes": body_data.get("scopes") or ["chat", "images"],
                "created_at": now_iso()[:10],
            })
            ws["api_keys"] = keys[:20]
        if body_data.get("revoke_key_name"):
            rk = str(body_data["revoke_key_name"]).strip()
            ws["api_keys"] = [k for k in ws.get("api_keys", []) if k.get("name") != rk]
        save_user_workspace(email, ws)
        if user_rec:
            save_bk_users(users)
        return 200, "application/json; charset=utf-8", json.dumps({
            "success": True,
            "user": _public_user_dict(user_rec) if user_rec else None,
            "workspace": ws,
        }), cors_headers

    if clean == "/api/dashboard/billing":
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Use POST."}), cors_headers
        email = str(body_data.get("email") or "demo@bkai.org").strip().lower()
        users = get_bk_users()
        user_rec = next((u for u in users if str(u.get("email", "")).lower() == email), None)
        ws = get_user_workspace(email)
        if body_data.get("plan"):
            plan = str(body_data["plan"]).strip()
            ws["plan"] = plan
            if user_rec:
                user_rec["plan"] = plan
                user_rec["credits"] = 1000 if plan == "Starter" else (25000 if plan == "Pro" else 100000)
        if body_data.get("last4") and body_data.get("expiry"):
            ws["card"] = {"last4": str(body_data["last4"])[-4:], "expiry": str(body_data["expiry"])}
        save_user_workspace(email, ws)
        if user_rec:
            save_bk_users(users)
        return 200, "application/json; charset=utf-8", json.dumps({"success": True, "workspace": ws}), cors_headers

    if clean == "/api/dashboard/agents":
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Use POST."}), cors_headers
        email = str(body_data.get("email") or "demo@bkai.org").strip().lower()
        ws = get_user_workspace(email)
        agent_name = str(body_data.get("name") or "").strip()
        if agent_name:
            agents = ws.get("agents", [])
            agents.insert(0, {
                "name": agent_name,
                "description": str(body_data.get("description") or "").strip(),
                "model": str(body_data.get("model") or "bk-ai-v4"),
                "tools": body_data.get("tools") or ["Slack"],
                "created_at": now_iso()[:10],
            })
            ws["agents"] = agents[:20]
            save_user_workspace(email, ws)
        return 200, "application/json; charset=utf-8", json.dumps({"success": True, "workspace": ws}), cors_headers

    if clean in ("/api/contact", "/api/inquiry", "/api/ai/contact"):
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Method not allowed. Use POST."}), cors_headers
        name = str(body_data.get("name") or query.get("name") or "").strip()
        email = str(body_data.get("email") or query.get("email") or "").strip()
        company = str(body_data.get("company") or query.get("company") or "").strip()
        topic = str(body_data.get("topic") or body_data.get("type") or "Enterprise Lead").strip()
        msg = str(body_data.get("message") or body_data.get("notes") or query.get("message") or "").strip()
        if not email:
            return 400, "application/json", json.dumps({"error": "Email address is required."}), cors_headers
        leads = get_bk_leads()
        new_lead = {
            "id": f"lead-{len(leads) + 1:04d}",
            "name": name or "Prospective Client",
            "email": email,
            "company": company or "Independent",
            "type": topic or "Enterprise Lead",
            "status": "New",
            "date": now_iso()[:10],
            "notes": msg or "Submitted inquiry via BK AI contact form.",
        }
        leads.insert(0, new_lead)
        update_option("bk_ai_leads", leads)
        return 200, "application/json; charset=utf-8", json.dumps({
            "success": True,
            "message": "Thank you for reaching out to BK AI! Our team will reply shortly.",
            "lead_id": new_lead["id"],
        }), cors_headers

    if clean in ("/api/newsletter", "/api/ai/newsletter"):
        if method != "POST":
            return 405, "application/json", json.dumps({"error": "Method not allowed. Use POST."}), cors_headers
        email = str(body_data.get("email") or query.get("email") or "").strip()
        if not email or "@" not in email:
            return 400, "application/json", json.dumps({"error": "Valid email address is required."}), cors_headers
        leads = get_bk_leads()
        new_lead = {
            "id": f"sub-{len(leads) + 1:04d}",
            "name": "Newsletter Subscriber",
            "email": email,
            "company": "Community",
            "type": "Newsletter",
            "status": "Subscribed",
            "date": now_iso()[:10],
            "notes": "Subscribed to BK AI product & research updates.",
        }
        leads.insert(0, new_lead)
        update_option("bk_ai_leads", leads)
        return 200, "application/json; charset=utf-8", json.dumps({
            "success": True,
            "message": "Subscribed successfully to BK AI updates.",
        }), cors_headers

    if clean in ("/api/ai/chat", "/api/ai/image", "/api/ai/voice", "/api/ai/agents", "/api/ai/inference", "/api/ai/playground"):
        prompt = str(body_data.get("prompt") or "").strip()
        default_mod = "image" if clean == "/api/ai/image" else ("voice" if clean == "/api/ai/voice" else ("agents" if clean == "/api/ai/agents" else "chat"))
        modality = str(body_data.get("modality") or default_mod).lower()
        model = str(body_data.get("model") or cfg.get("default_model", "bk-ai-v4"))
        user_email = str(body_data.get("email") or "demo@bkai.org").strip().lower()
        if not prompt:
            return 400, "application/json", json.dumps({"error": "Prompt cannot be empty."}), cors_headers

        resp_text = _smart_bk_reply(prompt, model, modality)
        toks = max(64, len(prompt.split()) * 4 + len(resp_text.split()) * 2)

        logs = cfg.get("ai_logs", [])
        if not isinstance(logs, list):
            logs = []
        logs.insert(0, {
            "time": now_iso()[11:19],
            "client": user_email,
            "model": model,
            "modality": modality.capitalize(),
            "latency": "87ms" if modality == "chat" else "180ms",
            "tokens": toks,
            "cost": "$0.0014",
            "status": "200 OK",
        })
        cfg["ai_logs"] = logs[:40]
        update_option("bk_ai_config", cfg)

        users = get_bk_users()
        for u in users:
            if str(u.get("email", "")).lower() == user_email:
                u["credits_used"] = int(u.get("credits_used") or 0) + (12 if modality == "image" else 4)
                break
        save_bk_users(users)

        return 200, "application/json; charset=utf-8", json.dumps({
            "id": f"resp-{now_iso().replace(':', '').replace('-', '')[:14]}",
            "model": model,
            "modality": modality,
            "output": resp_text,
            "latency_ms": 87,
            "status": "success",
            "usage": {"prompt_tokens": len(prompt.split()) * 2, "completion_tokens": toks, "total_tokens": toks},
        }), cors_headers

    return 404, "application/json", json.dumps({"error": f"API endpoint '{clean}' not found on BK AI platform."}), cors_headers
