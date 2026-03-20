# Scraping Skill

Turn any website into structured data. Handles anti-bot protection, pagination, CAPTCHAs, and proxies automatically. Just describe what you need.

## How it works

The moment you mention scraping, extracting, or collecting data from a website, the skill activates. You don't call a command — it just kicks in.

It starts by asking a few short questions to understand what you're after: the target URL, which fields you want, and how you want the output delivered. Each question has a sensible default, so most of the time you're just pressing Enter.

Then it sends a reconnaissance agent to inspect the site. The agent opens the page in a real browser, watches the network traffic, and looks for hidden JSON APIs. If it finds one, it converts the cURL call to Python, tests it live, and asks if that's enough. Often, that's all you need.

If the site is protected, it doesn't just fail. It looks at the protection stack — Cloudflare, DataDome, PerimeterX, or whatever — and picks the right tool from a 4-level escalation ladder. It might use plain `requests` for a static page, `curl_cffi` for TLS fingerprinting, or a full anti-detect browser like scrapling or camoufox for something heavier.

Once the approach is settled, it generates a ready-to-run Python script with retry logic, rate limiting, and logging already wired in. Then it runs it. No extra steps.

## Installation

**Note:** Installation differs by platform.

### Claude Code (Official Marketplace)

```bash
/plugin install scraping-skill@claude-plugins-official
```

Or from this repository:

```bash
/plugin marketplace add batuhansedir/scraping-skill
/plugin install scraping-skill@batuhansedir/scraping-skill
```

To get the `/scrape` command globally (without the namespace prefix):

```bash
ln -s /path/to/scraping-skill/commands/scrape.md ~/.claude/commands/scrape.md
```

### Cursor

Search for "scraping-skill" in the plugin marketplace or install via `.cursor-plugin/plugin.json` when cloning locally.

### Codex

```bash
git clone https://github.com/batuhansedir/scraping-skill.git ~/.codex/scraping-skill
mkdir -p ~/.agents/skills
ln -s ~/.codex/scraping-skill/skills ~/.agents/skills/scraping-skill
```

Restart Codex to discover the skill.

### OpenCode

Add to your `opencode.json`:

```json
{
  "plugin": ["scraping-skill@git+https://github.com/batuhansedir/scraping-skill.git"]
}
```

### Gemini CLI

```bash
gemini extensions install https://github.com/batuhansedir/scraping-skill
```

To update:

```bash
gemini extensions update scraping-skill
```

### OpenClaw

```bash
openclaw plugins install github:batuhansedir/scraping-skill
```

## Usage

### Explicit command

```
/scrape https://example.com/products
```

### Passive activation

Just describe what you want:

> "Scrape all product listings from this site and save as CSV"
> "Extract job postings from this company's careers page"
> "Collect every URL from this blog's archive"

## The Workflow

1. **Planning** — answers 7 questions (one at a time, with defaults). Auth, scope, output format, dry run. Conditional questions only appear when relevant — asking about deduplication only makes sense for paginated crawls, so it's skipped for single pages.

2. **Reconnaissance** (`site-analyzer`) — opens the target in a real browser, captures all network requests, finds hidden APIs, detects WAF/CDN. If a working API is found, it converts the cURL to Python, tests it live, and stops early. Otherwise it generates a site profile saved to `.scraping/profiles/<domain>/`.

3. **Decision** — 6-factor analysis picks the starting level. API available? Static HTML? Anti-bot present? Data volume? Each factor narrows the choice. The selected level is shown to you with the reasoning before the script is generated.

4. **Script generation** — a ready-to-run Python script for the chosen level, with retry + exponential backoff, per-request logging, configurable rate limiting, and auth/pagination layers wired in when needed.

5. **Script review** (`script-reviewer`) — checks for code quality, security issues, exposed credentials, and anti-bot correctness before you run it.

6. **Execution** — the script is saved to `.scraping/output/<domain>-scraper.py` and run automatically. Output streams to you in real time.

7. **Output formatting** (`output-formatter`) — schema confirmation, optional cleaning pipeline, 5-row preview, then save or POST to webhook.

## What's Inside

### The Skill

**scraping** (`skills/scraping/SKILL.md`) — Passive context that triggers on any scraping-related request. Contains the full decision tree, escalation logic, agent orchestration map, and CAPTCHA strategy overview. Loads automatically; you never invoke it directly.

### The Command

**`/scrape`** (`commands/scrape.md`) — Explicit entry point. Accepts a URL as an argument or starts from Question 1.

### 8 Specialized Agents

| Agent | What it does |
|-------|-------------|
| `site-analyzer` | Opens the site in a browser, captures network traffic, detects APIs and WAFs, generates a site profile |
| `script-reviewer` | Reviews generated scripts for code quality, security, and anti-bot correctness |
| `anti-bot-advisor` | Identifies the protection stack, picks the right evasion tool, manages fingerprint profiles per domain |
| `pagination-detective` | Detects pagination type (page numbers, cursor, infinite scroll, load-more), maps filter/sort params |
| `data-mapper` | Suggests CSS selectors and XPath for your target fields, detects JSON-LD and Schema.org structured data |
| `proxy-manager` | Tests proxy health, handles rotation and geo-targeting, alerts when pool drops below 50% |
| `captcha-resolver` | Stealth avoidance → OCR → library built-ins → paid service → Bézier mouse simulation |
| `output-formatter` | Optional cleaning pipeline (whitespace, HTML tags, encoding), type validation, 5-row preview, save/send |

### Reference Documents

- `decision-tree.md` — 6-factor decision flowchart with escalation triggers
- `escalation-ladder.md` — Per-level tool list and Python script templates
- `api-detection.md` — How to find hidden REST/GraphQL/XHR APIs
- `anti-bot-catalog.md` — 8 tools with what they beat and code snippets
- `output-formats.md` — raw/JSON/CSV/markdown/webhook templates
- `model-selection.md` — Current leaderboard rankings per platform (updated from arena.ai)

## Escalation Ladder

| Level | Tools | When to use |
|-------|-------|-------------|
| 1 | `requests`, `httpx`, `beautifulsoup4`, `lxml` | Static HTML or clean JSON API |
| 2 | `curl_cffi`, `tls-client`, UA rotation | TLS fingerprint or header checks |
| 3 | `scrapling`, `camoufox`, `nodriver`, `botasaurus`, `DrissionPage` | Cloudflare, DataDome, PerimeterX |
| 4 | Proxy rotation added to Level 1-3 script | IP blocked or geo-restricted |

## Benchmark Results

Tested against the same sites and methodology used by the scrapling and mateuszbuda/webscraping-benchmark projects.

### Parsing Speed (100 iterations + 2 warm-up)

| Library | books.toscrape.com | quotes.toscrape.com | Ratio vs fastest |
|---------|-------------------|--------------------|--------------------|
| selectolax | 0.29ms | 0.08ms | 1.00x |
| lxml + cssselect | 0.43ms | 0.13ms | 1.5x |
| lxml raw | 0.47ms | 0.15ms | 1.6x |
| parsel/scrapy | 1.31ms | 0.34ms | 4.5x |
| bs4 + lxml | 6.14ms | 1.84ms | 21x |
| bs4 + html.parser | 7.68ms | 2.11ms | 26x |

### Anti-Bot Bypass (6 sites)

| Tool | books | quotes | httpbin/headers | httpbin/200 | browserscan | nopecha CF | Pass | Avg (ms) |
|------|-------|--------|-----------------|-------------|-------------|------------|------|----------|
| Level 1 — requests | ✓ | ✓ | ✓ | ✓ | ✗ | ✗ | 4/6 | — |
| Level 2 — curl_cffi | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | 5/6 | — |
| Level 3 — scrapling | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | 5/6 | 4,047ms |
| Level 3 — camoufox | ✓ | ✓ | ✓ | ✓ | ✓ | ✗ | 5/6 | 3,529ms* |
| Level 3 — nodriver | — | — | — | — | — | — | skipped† | — |

*camoufox after Firefox binary is cached. First run downloads 298MB.
†nodriver has a known syntax error on Python 3.14.

## Runtime Storage

The `.scraping/` folder is created in your working directory:

```
.scraping/
├── profiles/<domain>/
│   ├── site-profile.json           # Machine-readable site profile
│   ├── site-profile.md             # Human-readable summary
│   └── extraction-config.json      # CSS selectors and field definitions
├── fingerprints/<domain>.json      # Working browser fingerprint profiles
├── human-profiles/<name>.json      # Human behavior profiles (mouse, scroll, keystroke)
├── proxies/<session>.json          # Proxy pool health stats
└── output/<domain>-<ts>.<ext>      # Scraped data output files
```

## Platform Support

| Platform | Status | Notes |
|----------|--------|-------|
| Claude Code | Full | Native skills, agents, Playwright MCP |
| Cursor | Full | `.cursor-plugin/` registration |
| Codex | Full | git clone + symlink |
| OpenCode | Full | JS plugin + config injection |
| Gemini CLI | Full | `gemini-extension.json` + `GEMINI.md` |
| OpenClaw | Full | `openclaw.plugin.json` |

## Requirements

```bash
pip install requests httpx beautifulsoup4 lxml selectolax parsel  # Level 1
pip install curl-cffi tls-client fake-useragent                   # Level 2
pip install scrapling camoufox[geoip] botasaurus DrissionPage     # Level 3
playwright install chromium                                        # Level 3 browsers
```

See `requirements.txt` for the full list.

## Contributing

Skills, agents, and the command live directly in this repository.

1. Fork the repository
2. Add or edit files in `skills/`, `agents/`, or `commands/`
3. Run `python tests/run_all.py` to verify nothing is broken
4. Submit a PR

## Updating

```bash
/plugin update scraping-skill
```

## License

MIT
