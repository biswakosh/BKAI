<div align="center">

# BK AI — Unified AI Workspace & SaaS Platform

**An open-source, full-stack AI platform combining a modern Angular 22 frontend (`public_html/`), member dashboard, multi-modal AI studios, and a Python Workshop CMS + SQLite backend.**

[![License: MIT](https://img.shields.io/badge/License-MIT-00F5D4.svg)](LICENSE)
[![Python 3.11+](https://img.shields.io/badge/Python-3.11%2B-3776AB.svg)](https://www.python.org/)
[![Angular 22](https://img.shields.io/badge/Frontend-Angular%2022%20SPA-6C63FF.svg)](public_html/)
[![Database: SQLite](https://img.shields.io/badge/Database-SQLite-003B57.svg)](ws-content/)
[![Port: 3000](https://img.shields.io/badge/Server-Port%203000-brightgreen.svg)](#quickstart--installation)

[Platform Showcase PDF](public/assets/aistudio/BK-AI___Google_AI_Studio_51576a5d.pdf) · [Quickstart](#quickstart--installation) · [User Manual](#user-manual--operating-guide) · [Admin Guide](#admin--cpanel-guide) · [Full Development & Hire Us](#custom-development--commercial-inquiry)

</div>

---

## Table of Contents

1. [Overview](#overview)
2. [Platform Showcase & Technical Brief (PDF)](#platform-showcase--technical-brief-pdf)
3. [Key Features](#key-features)
4. [Quickstart & Installation](#quickstart--installation)
5. [Project Structure](#project-structure)
6. [User Manual — Operating Guide](#user-manual--operating-guide)
7. [Admin & cPanel Guide](#admin--cpanel-guide)
8. [REST API Reference](#rest-api-reference)
9. [Environment & Configuration](#environment--configuration)
10. [Contributing & Open Source License](#contributing--open-source-license)
11. [Custom Development & Commercial Inquiry](#custom-development--commercial-inquiry)

---

## Overview

**BK AI** is an open-source, self-contained AI SaaS platform designed to be cloned, customized, and deployed immediately with zero external database setup. It pairs a high-craft Angular 22 SPA in [`public_html/`](public_html/) with a lightweight Python 3.11 HTTP server and SQLite-backed **Workshop CMS** backend (`workshop/`, `ws_admin/`, `ws_includes/`).

Whether you are evaluating the open-source architecture, launching your own branded AI product, or looking to partner with us for a full-scale commercial build, everything runs out of the box on port `3000`.

---

## Platform Showcase & Technical Brief (PDF)

An official PDF brief showcasing the **BK AI** architecture, design system, and product workflow is included inside the repository:

- **Repository File**: [`public/assets/aistudio/BK-AI___Google_AI_Studio_51576a5d.pdf`](public/assets/aistudio/BK-AI___Google_AI_Studio_51576a5d.pdf)
- **Live In-App Viewer**: Start the server and open **`/#showcase-pdf`** on the home page (or visit `/assets/aistudio/BK-AI___Google_AI_Studio_51576a5d.pdf` directly in your browser).

---

## Key Features

- **Modern Marketing Frontend (`public_html/`)**: Responsive landing experience showcasing BK AI Neural Engine, Workflow Builder, Integrations marquee, Live Chat & Image demos, Pricing tiers, FAQ, Blog, Changelog, Documentation (`/docs`), and the embedded Showcase PDF viewer (`/#showcase-pdf`).
- **Member Authentication & Workspace Dashboard (`/dashboard`)**:
  - Sign up (`/signup`), Sign in (`/login`), and one-click Demo workspace access.
  - Interactive **AI Chat Studio** (`/dashboard/chat`)
  - **AI Image Studio** (`/dashboard/images`)
  - **Voice Studio** (`/dashboard/voice`)
  - **Autonomous Agents** (`/dashboard/agents`)
  - **Usage Analytics** (`/dashboard/usage`), **API Keys (`bk_live_...`)** (`/dashboard/api-keys`), **Billing & Plans** (`/dashboard/billing`), **Team & RBAC** (`/dashboard/team`), and **Workspace Settings** (`/dashboard/settings`).
- **Workshop CMS & Admin Control Center (`/ws-admin/bk-ai`)**:
  - Manage platform branding, enabled AI models, plan pricing/credits, registered member workspaces, API keys, agent logs, and incoming `/contact` leads.
  - Integrated cPanel-style **Public HTML Manager** (`/ws-admin/public-html`), **SQLite DB Manager**, and built-in **WAF Security Engine**.

---

## Quickstart & Installation

### Prerequisites

- **Python 3.11+** (standard library powered — zero heavy native dependencies required for the backend)
- **Git** (optional, for cloning)
- **Node.js 18+** or **Bun** (optional, if running `npm run build` / `npm run lint` scripts via `package.json`)

### Step 1: Clone the Repository

```bash
git clone <your-github-repo-url> bk-ai
cd bk-ai
```

### Step 2: Initialize the Database

Run Workshop CMS migrations to initialize the SQLite database in `ws-content/workshop.db`:

```bash
python3 manage.py migrate
```

### Step 3: Verify Health & Start the Server (Port `3000`)

```bash
python3 manage.py check
python3 manage.py runserver 0.0.0.0:3000
```

Or using `npm`:

```bash
npm run build
npm run dev
```

Open your browser at **http://localhost:3000**!

---

## Project Structure

```text
bk-ai/
├── README.md                          # GitHub repository template & User Manual
├── LICENSE                            # MIT Open-Source License
├── package.json                       # Dev, build & lint runner scripts (port 3000)
├── manage.py                          # CLI entry point (migrate, check, runserver)
├── ws_config.py                       # Core configuration, SQLite & cookie settings
├── public/
│   └── assets/
│       └── aistudio/
│           └── BK-AI___Google_AI_Studio_51576a5d.pdf  # Embedded Platform Showcase PDF
├── public_html/                       # Compiled Angular 22 SPA & pre-rendered SSG pages
│   ├── index.html                     # Home entry (with #showcase-pdf section)
│   ├── contact                        # Contact & Custom Development inquiry page
│   ├── dashboard/                     # Member workspace dashboard views
│   └── chunk-*.js / main-*.js         # Modular ES chunks & hydration runtime
├── workshop/
│   ├── server.py                      # Built-in HTTP WSGI/ASGI-style dev server
│   ├── urls.py                        # Central URL router (SPA, /api/*, /ws-admin/*)
│   └── ...
├── ws_admin/
│   ├── views.py                       # Admin dashboard & cPanel router
│   ├── views_bk_ai.py                 # BK AI backend manager, APIs & SQLite helpers
│   ├── views_public_html.py           # Public HTML static/SPA hosting controller
│   └── ...
├── ws_includes/
│   ├── auth.py                        # Session & bearer token authentication
│   ├── db.py                          # SQLite connection & Workshop schema helpers
│   └── rest_api.py                    # Core CMS REST endpoints
└── ws-content/
    └── workshop.db                    # Auto-created SQLite database (after migrate)
```

---

## User Manual — Operating Guide

Follow this step-by-step guide after starting BK AI locally or on your server:

### 1. First-Time Platform Setup (if fresh database)

If `ws-content/workshop.db` has not been installed yet, navigate to **`http://localhost:3000/ws-admin/`** (or run `python3 manage.py migrate`). If prompted by the Workshop installer:
1. Choose a **Site Title** (e.g., `BK AI`).
2. Enter your **Admin Username**, **Password**, and **Email**.
3. Click **Install** — your SQLite database, tables, and default AI workspace configuration will be provisioned automatically.

### 2. Exploring the Public Platform & Showcase PDF

- Visit **`/`** to browse the **BK AI** product suite, interactive Chat & Image demos, Pricing calculator, FAQ, and the **Platform Showcase & Open-Source Manual (`/#showcase-pdf`)** section.
- Use **Open Full PDF** to view the showcase document full-screen or **Download PDF** to save a local copy.
- Visit **`/contact`** to test or submit partnership, licensing, or custom development inquiries.

### 3. Signing Up & Using the Member Dashboard (`/dashboard`)

1. Click **Start building free** (`/signup`) or **Sign in** (`/login`).
2. Create a new account with your name, email, and password — or use the **Try Demo Account** button on `/login` (`demo@bkai.org`) to explore immediately.
3. Inside **`/dashboard`**, use the left sidebar to access:
   - **Overview**: Real-time request metrics, credit balance, and quick actions.
   - **AI Chat Studio (`/dashboard/chat`)**: Send multi-turn prompts across BK AI models (`bk-ai-v4`, `GPT-4o`, `Claude`, `Gemini`) with conversation history.
   - **AI Image Studio (`/dashboard/images`)**: Generate artwork using style presets (`Photoreal`, `3D Glass`, `Isometric`, `Cinematic`) and manage outputs.
   - **Voice Studio (`/dashboard/voice`)**: Synthesize speech across multiple voices and languages.
   - **Autonomous Agents (`/dashboard/agents`)**: Inspect, trigger, and monitor automated workflow agents.
   - **API Keys (`/dashboard/api-keys`)**: Generate or revoke scoped `bk_live_...` API keys for external integrations.
   - **Billing (`/dashboard/billing`)** & **Team (`/dashboard/team`)**: Switch subscription plans, invite collaborators, and update workspace settings (`/dashboard/settings`).

---

## Admin & cPanel Guide

Administrators manage both the CMS infrastructure and the BK AI SaaS configuration from the Workshop Backend:

1. **Sign In**: Navigate to **`http://localhost:3000/ws-login`** with your administrator credentials.
2. **BK AI Platform Control (`/ws-admin/bk-ai`)**:
   - **Overview & Telemetry**: Monitor total users, active workspaces, generated assets, API keys, and lead submissions.
   - **Users & Credits**: Adjust user roles (`member`, `admin`), plans (`Starter`, `Pro`, `Enterprise`), or allocate/reset workspace credits.
   - **Models & Pricing Config**: Toggle supported AI models, set default rate limits, and update developer contact metadata (`developer_email`).
   - **Leads & Support Inbox**: View every submission sent from `/contact` and `/newsletter` directly in the admin table.
3. **Public HTML Manager (`/ws-admin/public-html`)**: Inspect, upload, toggle SPA fallback routing, or manage files inside `public_html/`.

---

## REST API Reference

All dynamic dashboard, authentication, AI studio, and contact endpoints are served cleanly under `/api/*`:

| Method | Endpoint | Purpose | Auth Required |
| :--- | :--- | :--- | :---: |
| `POST` | `/api/auth/signup` | Register a new member workspace | Public |
| `POST` | `/api/auth/login` | Authenticate user & issue session cookie | Public |
| `POST` | `/api/auth/demo` | Sign into the pre-seeded demo workspace | Public |
| `POST` | `/api/auth/logout` | Clear active user session | Member |
| `GET` | `/api/auth/me` | Retrieve current user & workspace state | Member |
| `GET` | `/api/dashboard/overview` | Fetch usage metrics, credits & recent activity | Member |
| `POST` | `/api/ai/chat` | Send chat completion prompt & persist history | Member |
| `POST` | `/api/ai/image` | Submit image generation job | Member |
| `POST` | `/api/ai/voice` | Run text-to-speech synthesis | Member |
| `GET/POST` | `/api/ai/agents` | List or execute workflow agents | Member |
| `GET/POST/DELETE` | `/api/dashboard/api-keys` | Create, list, or revoke `bk_live_...` API keys | Member |
| `POST` | `/api/dashboard/billing` | Upgrade/change plan tier | Member |
| `GET/POST` | `/api/dashboard/team` | Manage workspace collaborators | Member |
| `POST` | `/api/dashboard/settings` | Update profile and workspace preferences | Member |
| `POST` | `/api/contact` | Store contact / custom development inquiry leads | Public |
| `POST` | `/api/newsletter` | Subscribe an email to product updates | Public |

---

## Environment & Configuration

Default runtime configuration lives in [`ws_config.py`](ws_config.py):

- **Server Port**: `3000` (configured via `python3 manage.py runserver 0.0.0.0:3000`)
- **Database**: SQLite at `ws-content/workshop.db` (zero external DB daemon needed)
- **Developer Contact Metadata**: Configured in `ws_admin/views_bk_ai.py` (`developer_email`: `md.delowarhossen.pathan@gmail.com`)

Verification commands:

```bash
# Run Python syntax validation across all backend modules
npm run lint

# Run Django/Workshop system & schema checks
npm run build
```

---

## Contributing & Open Source License

Contributions, bug reports, and feature pull requests are welcome:

1. Fork this repository on GitHub.
2. Create a feature branch (`git checkout -b feat/your-feature`).
3. Commit clear, focused changes and verify `npm run lint` & `npm run build` pass.
4. Open a Pull Request describing your changes.

This project is open-source and distributed under the **MIT License** — see [`LICENSE`](LICENSE) for full terms.

---

## Custom Development & Commercial Inquiry

Looking to **adopt BK AI for full-scale commercial development**, **commission custom AI features/integrations**, **white-label the UI & branding**, or **deploy a dedicated enterprise instance**?

- **Lead Developer Email**: [md.delowarhossen.pathan@gmail.com](mailto:md.delowarhossen.pathan@gmail.com)
- **Interactive Inquiry Form**: Open **`/contact`** inside the running platform and select **`Custom development & full build`** or **`Open-source licensing & deployment`**.
- **Showcase & Architecture Brief**: Review [`public/assets/aistudio/BK-AI___Google_AI_Studio_51576a5d.pdf`](public/assets/aistudio/BK-AI___Google_AI_Studio_51576a5d.pdf) before reaching out with your project scope.
