# 🕷️ scraping-skill

> **Turn any website into structured data. Just describe what you need.**

Handles anti-bot protection, pagination, CAPTCHAs, and proxies automatically — across Claude Code, Cursor, Codex, Gemini CLI, and more.

The moment you mention scraping, extracting, or collecting data from a website, the skill activates. **You don't call a command — it just kicks in.**

---

## ✨ How It Works

1. Asks up to **13 questions** about your target, fields, auth, and output format — each with sensible defaults, so most of the time you're just pressing Enter
2. Runs a **3-phase workflow**: Reconnaissance → URL Collection → Detail Scraping
3. Sends a **reconnaissance agent** to inspect the site in a real browser, watch network traffic, and hunt for hidden JSON APIs
4. If a hidden API is found — it converts the cURL to Python, tests it live, and stops early. **Often that's all you need.**
5. If the site is protected, it analyzes the stack (Cloudflare, DataDome, PerimeterX…) and picks the right tool from a **4-level escalation ladder**
6. Generates a ready-to-run Python script with retry logic, rate limiting, and logging already wired in — then **runs it automatically**

---

## 📦 Installation

> ℹ️ Installation differs by platform — pick yours below.

### Claude Code (Official Marketplace)

```bash
/plugin install scraping-skill@claude-plugins-official
```

Or from this repository:

```bash
/plugin marketplace add tpaine1737/scraping-skill
/plugin install scraping-skill@tpaine1737/scraping-skill
```

To get the `/scrape` command globally:

```bash
ln -s /path/to/scraping-skill/commands/scrape.md ~/.claude/commands/scrape.md
```

### Cursor

Search for **"scraping-skill"** in the plugin marketplace, or install via `.cursor-plugin/plugin.json` when cloning locally.

### Codex

```bash
git clone https://github.com/tpaine1737/scraping-skill.git ~/.codex/scraping-skill
mkdir -p ~/.agents/skills
ln -s ~/.codex/scraping-skill/skills ~/.agents/skills/scraping-skill
```

Restart Codex to discover the skill.

### OpenCode

Add to your `opencode.json`:

```json
{
  "plugin": ["scraping-skill@git+https://github.com/tpaine1737/scraping-skill.git"]
}
```

### Gemini CLI

```bash
gemini extensions install https://github.com/tpaine1737/scraping-skill
# To update later:
gemini extensions update scraping-skill
```

### OpenClaw

```bash
openclaw plugins install github:tpaine1737/scraping-skill
```

---

## 🚀 Usage

### Explicit command

```
/scrape https://example.com/products
```

### Passive activation

Just describe what you want in plain language:

```
"Scrape all product listings from this site and save as CSV"
"Extract job postings from this company's careers page"
"Collect every URL from this blog's archive"
```

---

## 🔄 The Workflow

```
Planning → Reconnaissance → URL Collection → Detail Scraping → Review → Execution → Output
```

### 1. 📋 Planning
Answers up to 13 questions — one at a time, with defaults. Auth, scope, output format, dry run, scheduling, deduplication. Conditional questions only appear when relevant (e.g. deduplication is only asked for paginated crawls).

### 2. 🔍 Reconnaissance (`site-analyzer`)
Opens the target in a real browser, captures all network requests, finds hidden APIs, detects WAF/CDN. If a working API is found — cURL gets converted to Python, tested live, and the workflow stops early. Otherwise it generates a site profile saved to `.scraping/profiles/<domain>/`.

### 3. 🧠 Decision
A 6-factor analysis picks the starting level: API available? Static HTML? Anti-bot present? Data volume? Each factor narrows the choice. **The selected level is shown to you with the reasoning before any script is generated.**

### 4. ⚙️ Script Generation
A ready-to-run Python script for the chosen level — with retry + exponential backoff, per-request logging, configurable rate limiting, and auth/pagination layers wired in when needed.

### 5. 🔎 Script Review (`script-reviewer`)
Checks for code quality, security issues, exposed credentials, and anti-bot correctness before you run it.

### 6. ▶️ Execution
Script is saved to `.scraping/output/<domain>-scraper.py` and run automatically. Output streams to you in real time.

### 7. 📤 Output Formatting (`output-formatter`)
Schema confirmation, optional 3-step cleaning pipeline, 5-row preview, then save or POST to webhook.

---

## 🪜 Escalation Ladder

| Level | Tools | When to use |
|-------|-------|-------------|
| 1 | `requests`, `httpx`, `beautifulsoup4`, `lxml` | Static HTML or clean JSON API |
| 2 | `curl_cffi`, `tls-client`, UA rotation | TLS fingerprint or header checks |
| 3 | `scrapling`, `camoufox`, `nodriver`, `botasaurus`, `DrissionPage` | Cloudflare, DataDome, PerimeterX |
| 4 | Proxy rotation added to Level 1–3 script | IP blocked or geo-restricted |

---

## 🤖 8 Specialized Agents

| Agent | Model | What it does |
|-------|-------|-------------|
| `site-analyzer` | sonnet | Opens the site in a browser, captures network traffic, detects APIs and WAFs, generates a site profile |
| `script-reviewer` | sonnet | Reviews generated scripts for code quality, security, and anti-bot correctness |
| `anti-bot-advisor` | sonnet | Identifies the protection stack, picks the right evasion tool, manages saveable fingerprint profiles per domain |
| `pagination-detective` | sonnet | Detects pagination type (page numbers, cursor, infinite scroll, load-more), maps filter/sort params |
| `data-mapper` | sonnet | Suggests CSS selectors and XPath for target fields, detects JSON-LD and Schema.org structured data |
| `proxy-manager` | haiku | Tests proxy health, handles rotation and geo-targeting, alerts when pool drops below 50% |
| `captcha-resolver` | sonnet | Stealth avoidance → OCR → library built-ins → paid service → Bézier mouse simulation |
| `output-formatter` | haiku | Optional 3-step cleaning pipeline (whitespace, HTML tags, encoding), type validation, 5-row preview, save/send |

> 💡 **Model column is Claude Code only.** Other platforms use their globally configured model. See [`platform-tools.md`](skills/scraping/references/platform-tools.md) for per-platform model guidance.

---

## 🦾 Human Behavior Simulation

The `captcha-resolver` and `anti-bot-advisor` agents include a full human behavior engine:

- **Bézier mouse paths** — natural acceleration and deceleration curves
- **Micro-jitter** — subtle random position noise
- **Scroll momentum** — physics-based scroll simulation
- **Keystroke variation** — timing variation between keystrokes
- **Saveable profiles** — behavior profiles saved per domain to `.scraping/human-profiles/<name>.json` and reused across sessions

---

## 📊 Benchmark Results

Tested against the same sites and methodology used by the scrapling and mateuszbuda/webscraping-benchmark projects.

### ⚡ Parsing Speed (100 iterations + 2 warm-up)

| Library | books.toscrape.com | quotes.toscrape.com | Ratio vs fastest |
|---------|-------------------|--------------------|--------------------|
| **selectolax** | **0.29ms** | **0.08ms** | **1.00x** 🏆 |
| lxml + cssselect | 0.43ms | 0.13ms | 1.5x |
| lxml raw | 0.47ms | 0.15ms | 1.6x |
| parsel/scrapy | 1.31ms | 0.34ms | 4.5x |
| bs4 + lxml | 6.14ms | 1.84ms | 21x |
| bs4 + html.parser | 7.68ms | 2.11ms | 26x |

### 🛡️ Anti-Bot Bypass (6 sites)

| Tool | books | quotes | httpbin/headers | httpbin/200 | browserscan | nopecha CF | Pass | Avg (ms) |
|------|:-----:|:------:|:---------------:|:-----------:|:-----------:|:----------:|:----:|:--------:|
| Level 1 — requests | ✅ | ✅ | ✅ | ✅ | ❌ | ❌ | 4/6 | — |
| Level 2 — curl_cffi | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | 5/6 | — |
| Level 3 — scrapling | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | 5/6 | 4,047ms |
| Level 3 — camoufox | ✅ | ✅ | ✅ | ✅ | ✅ | ❌ | 5/6 | 3,529ms* |
| Level 3 — nodriver | — | — | — | — | — | — | skipped† | — |

*camoufox after Firefox binary is cached. First run downloads ~298MB.  
†nodriver has a known syntax error on Python 3.14.

---

## 📁 What's Inside

### The Skill

**`skills/scraping/SKILL.md`** — Passive context that triggers on any scraping-related request. Contains the full decision tree, escalation logic, agent orchestration map, and CAPTCHA strategy overview. Loads automatically — you never invoke it directly.

### The Command

**`commands/scrape.md`** — Explicit entry point. Accepts a URL as an argument or starts from Question 1.

### Reference Documents

All reference docs live under `skills/scraping/references/`:

| File | Contents |
|------|----------|
| `decision-tree.md` | 6-factor decision flowchart with escalation triggers |
| `escalation-ladder.md` | Per-level tool list and Python script templates |
| `api-detection.md` | How to find hidden REST/GraphQL/XHR APIs |
| `anti-bot-catalog.md` | 8 tools with what they beat and code snippets |
| `output-formats.md` | raw/JSON/CSV/markdown/webhook templates |
| `model-selection.md` | Current leaderboard rankings per platform (updated from arena.ai) |
| `platform-tools.md` | Tool name mappings and agent invocation syntax per platform |

---

## 🗂️ Runtime Storage

The `.scraping/` folder is created in your working directory:

```
.scraping/
├── profiles/<domain>/
│   ├── site-profile.json           # Machine-readable site profile
│   ├── site-profile.md             # Human-readable summary
│   └── extraction-config.json      # CSS selectors and field definitions
├── fingerprints/<domain>.json      # Saveable browser fingerprint profiles
├── human-profiles/<name>.json      # Human behavior profiles (mouse, scroll, keystroke)
├── proxies/<session>.json          # Proxy pool health stats
└── output/<domain>-<ts>.<ext>      # Scraped data output files
```

---

## 🖥️ Platform Support

| Platform | Status | Notes |
|----------|:------:|-------|
| Claude Code | ✅ Full | Native skills, agents, Playwright MCP |
| Cursor | ✅ Full | `.cursor-plugin/` registration |
| Codex | ✅ Full | git clone + symlink |
| OpenCode | ✅ Full | JS plugin + config injection |
| Gemini CLI | ✅ Full | `gemini-extension.json` + `GEMINI.md` |
| OpenClaw | ✅ Full | `openclaw.plugin.json` |

> 🔧 For per-platform tool name mappings (e.g. `Task` → `@mention`, `Bash` → shell tool), see [`platform-tools.md`](skills/scraping/references/platform-tools.md).

---

## 📋 Requirements

```bash
# Level 1 — Static HTML & APIs
pip install requests httpx beautifulsoup4 lxml selectolax parsel

# Level 2 — TLS fingerprinting & header evasion
pip install curl-cffi tls-client fake-useragent

# Level 3 — Full anti-bot browsers
pip install scrapling camoufox[geoip] botasaurus DrissionPage
playwright install chromium
```

See `requirements.txt` for the full list.

---

## 🤝 Contributing

Skills, agents, and the command live directly in this repository.

1. Fork the repository
2. Add or edit files in `skills/`, `agents/`, or `commands/`
3. Run `python tests/run_all.py` to verify nothing is broken
4. Submit a PR

---

## 🔄 Updating

```bash
/plugin update scraping-skill
```

---

## 📄 License

MIT
