# Model Selection Guide

This guide covers which model to use for each scraping agent, across all supported platforms. Claude Code supports per-agent model selection via frontmatter. All other platforms use a single global model — choose based on the most demanding agent in your session.

Rankings sourced from [Arena.ai Leaderboard](https://arena.ai/leaderboard) — updated March 2026.

---

## Agent Tiers

Each agent is classified by reasoning complexity:

| Agent | Tier | Why |
|-------|------|-----|
| `site-analyzer` | **High** | Network analysis, API detection, cURL→Python conversion, JS evaluation, WAF identification |
| `anti-bot-advisor` | **High** | Protection stack analysis, fingerprint profile generation, evasion strategy reasoning |
| `captcha-resolver` | **High** | Multi-step escalation logic, Bézier curve code generation, OCR strategy |
| `script-reviewer` | **High** | Security vulnerability detection, code quality analysis, anti-bot best practices |
| `pagination-detective` | **Medium** | Pagination pattern detection, filter/sort parameter mapping |
| `data-mapper` | **Medium** | CSS/XPath selector suggestion, structured data detection, schema inference |
| `proxy-manager` | **Low** | Health check logic, pool rotation, geo filtering — straightforward tasks |
| `output-formatter` | **Low** | Schema detection, data cleaning, validation, format conversion |

---

## Current Frontier Model Rankings (Arena.ai, March 2026)

| Rank | Model | Provider | Arena Score |
|------|-------|----------|-------------|
| 1 | `claude-opus-4-6-thinking` | Anthropic | 1501 |
| 2 | `claude-opus-4-6` | Anthropic | 1501 |
| 3 | `gemini-3.1-pro-preview` | Google | 1493 |
| 4 | `grok-4.20-beta1` | xAI | 1492 |
| 5 | `gemini-3-pro` | Google | 1486 |
| 6 | `gpt-5.4-high` | OpenAI | 1485 |
| 7 | `gpt-5.3-codex` | OpenAI | 1480 |
| 8 | `gemini-3-flash` | Google | 1474 |
| 9 | `claude-sonnet-4-6` | Anthropic | ~1470 |
| — | `gemini-2.5-pro` | Google | 1248 (vision) |

---

## Platform-Specific Model Recommendations

### Claude Code

Claude Code supports per-agent model via frontmatter `model:` field.

| Tier | Model | Cost | Notes |
|------|-------|------|-------|
| Max Performance | `opus` → `claude-opus-4-6` | $$$ | #1-2 on Arena — best for complex recon + anti-bot |
| Balanced (default) | `sonnet` → `claude-sonnet-4-6` | $$ | Best price/performance for most sessions |
| Low Cost | `haiku` → `claude-haiku-4-5` | $ | Fast, cheap — use for proxy-manager, output-formatter |

**This plugin's defaults:**
- High-tier agents → `model: sonnet`
- Low-tier agents → `model: haiku`

To upgrade for max performance, change High-tier agents to `model: opus` in their frontmatter.

---

### OpenAI / Codex

Global model. Set in Codex configuration or environment.

| Tier | Model | Arena Rank | Notes |
|------|-------|------------|-------|
| Max Performance | `gpt-5.4-high` | #6 | Top OpenAI model — best reasoning for anti-bot |
| Balanced (recommended) | `gpt-5.3-codex` | #8 | Strong and faster than gpt-5.4 |
| Low Cost | `gpt-4.1-nano` | — | Simple scraping only, no anti-bot |

**Recommendation:** Use `gpt-5.3-codex` for full sessions. Upgrade to `gpt-5.4-high` for heavily protected sites (Level 3+).

---

### Google Gemini CLI

Global model. Set via `--model` flag or Gemini CLI config.

| Tier | Model | Arena Rank | Notes |
|------|-------|------------|-------|
| Max Performance (preview) | `gemini-3.1-pro-preview` | #3 | Newest preview — top Gemini model |
| Max Performance (stable) | `gemini-3-pro` | #5 | Best for vision + complex reasoning |
| Balanced (recommended) | `gemini-3-flash` | #9 | Fast, strong, widely available |
| Previous Gen | `gemini-2.5-pro` | #9 vision | Still solid if 3.x not available |

**Recommendation:** Use `gemini-3-flash` for most sessions — strong performance at lower cost. Use `gemini-3.1-pro-preview` for Level 3+ sites.

---

### OpenCode

Global model in `opencode.json`. OpenCode supports any provider — choose based on the [Arena.ai leaderboard](https://arena.ai/leaderboard) or your cost preference. See the Claude Code, OpenAI, and Gemini sections above for model tier guidance.

---

### OpenClaw

Global model in OpenClaw config. OpenClaw supports all major providers — choose based on the [Arena.ai leaderboard](https://arena.ai/leaderboard) or your cost preference. See the Claude Code, OpenAI, and Gemini sections above for model tier guidance.

---

## Decision Guide: Which Tier Do I Need?

```
What are you scraping?
├── Static HTML, no protection (Level 1)
│   → Low Cost model is fine
│   → haiku / gpt-4.1-nano / gemini-3-flash
│
├── TLS fingerprint / header check (Level 2)
│   → Medium tier minimum
│   → sonnet / gpt-5.3-codex / gemini-3-flash
│
├── Cloudflare / DataDome / PerimeterX (Level 3)
│   → High tier strongly recommended
│   → sonnet or opus / gpt-5.3-codex / gemini-3-pro
│
├── Complex authentication + anti-bot + CAPTCHA
│   → Max Performance
│   → opus / gpt-5.4-high / gemini-3.1-pro-preview
│
└── Proxy rotation only (Level 4, no anti-bot)
    → Low Cost is fine
    → haiku / gpt-4.1-nano / gemini-3-flash
```

---

## Planning Phase Question

During the planning phase (Question 14, optional), Claude will ask:

> "Do you want to optimize for **cost** or **performance**?
> - **Cost:** Uses lightweight models for simple agents (faster, cheaper — good for Level 1-2)
> - **Performance:** Uses the most capable model for all agents (better results on Level 3+ sites)
> - **Balanced (default):** Uses capable models for complex agents, lightweight for simple ones"

On **Claude Code**, this changes the `model:` field per-agent.
On **other platforms**, this informs which global model to recommend for the session.

---

## Configuring Model per Platform

### Claude Code — per agent (frontmatter)
```yaml
model: opus    # claude-opus-4-6 — max performance
model: sonnet  # claude-sonnet-4-6 — balanced (default)
model: haiku   # claude-haiku-4-5 — low cost
model: inherit # use whatever user selected
```

### OpenCode — global
```json
{ "model": "anthropic/claude-sonnet-4-6" }
```

### OpenClaw — global
```json
{ "model": { "default": "claude-sonnet-4-6", "provider": "anthropic" } }
```

### Gemini CLI — flag
```bash
gemini --model gemini-3-flash "scrape this site..."
```

### Codex — environment / config
```bash
export OPENAI_MODEL=gpt-5.3-codex
```
