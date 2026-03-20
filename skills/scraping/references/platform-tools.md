# Platform Tool Mappings

This skill was built for Claude Code but works across multiple AI coding platforms. Use this table to translate tool references when running on other platforms.

---

## Model Selection

The `model:` field in agent frontmatter is **Claude Code-specific**. All other platforms ignore it and use their own model selection.

### Claude Code
Agent files specify model directly:
- `model: sonnet` → `claude-sonnet-4-6` (complex reasoning)
- `model: haiku` → `claude-haiku-4-5` (fast, lightweight tasks)
- `model: opus` → `claude-opus-4-6` (most capable)
- `model: inherit` → use whatever model the user currently has selected

**This plugin uses:**
- `sonnet` for: site-analyzer, script-reviewer, anti-bot-advisor, pagination-detective, data-mapper, captcha-resolver
- `haiku` for: proxy-manager, output-formatter

### OpenCode
Set model globally in `opencode.json` — applies to all agents. Choose any model from your preferred provider (see `model-selection.md` for tier guidance):
```json
{
  "model": "<your-preferred-model>",
  "plugin": ["scraping-skill@git+https://..."]
}
```
The `model:` field in agent `.md` files is ignored by OpenCode.

### OpenClaw
Set model globally in OpenClaw config — the `model:` field in skill files is ignored. Choose any model from your preferred provider (see `model-selection.md` for tier guidance):
```json
{
  "model": { "default": "<your-preferred-model>" }
}
```
Skills load from the `skills/` directory via `openclaw.plugin.json` declaration.

### Cursor
Model is selected in **Cursor Settings → Models**. The `model:` frontmatter field is ignored. All agents use the globally selected model.

### Codex
Model is controlled by OpenAI/Codex configuration. The `model:` field is ignored. All agents use the configured OpenAI model (gpt-4.1, o3, gpt-4.1-nano, etc.).

### Gemini CLI
Always uses Gemini models. The `model:` field is ignored. Model selection is set via Gemini CLI configuration.

---

## Tool Name Mapping

| Claude Code | Gemini CLI | OpenCode | Codex | OpenClaw |
|-------------|-----------|----------|-------|---------|
| `Skill` tool | `activate_skill` | native `skill` tool | skill discovery | skill auto-load |
| `Task` + subagent | subagent spawn | `@mention` syntax | agent spawn | tool call |
| `TodoWrite` | todo equivalent | `todowrite` | tasks | — |
| `Read` | read file tool | native file tool | native file tool | native file tool |
| `Write` | write file tool | native file tool | native file tool | native file tool |
| `Edit` | edit file tool | native file tool | native file tool | native file tool |
| `Bash` | shell tool | shell tool | shell tool | shell tool |
| `Glob` | file search tool | file search | file search | file search |
| `Grep` | content search | content search | content search | content search |
| `WebFetch` | web fetch tool | web fetch | web fetch | web fetch |
| `Agent` (subagent) | subagent | `@mention` | agent | tool call |

---

## Agent-Browser Availability

| Platform | agent-browser | Notes |
|----------|--------------|-------|
| Claude Code | Via firecrawl MCP (`mcp__plugin_playwright_playwright__browser_*`) | Install firecrawl plugin |
| Gemini CLI | Via browser tools | Check platform docs |
| OpenCode | Via browser integration | Platform dependent |
| Codex | Limited | Use Playwright directly |

---

## Playwright MCP Availability

| Platform | Playwright MCP | Tool prefix |
|----------|---------------|-------------|
| Claude Code | Full support | `mcp__plugin_playwright_playwright__` |
| Others | Direct Playwright | Use Python playwright library instead |

When Playwright MCP is unavailable, `site-analyzer` falls back to:
1. `WebFetch` for basic page fetching
2. Python `playwright` library via `Bash` tool

---

## Invoking Agents Per Platform

### Claude Code
```
Use the Agent tool to invoke site-analyzer
```

### Gemini CLI
```
activate_skill site-analyzer
```

### OpenCode
```
@site-analyzer analyze this URL
```

### Codex
```
Spawn site-analyzer agent with URL context
```

---

## Skill Activation Per Platform

### Claude Code
Passive: describe a scraping task → skill auto-activates
Explicit: `/scrape <url>`

### Gemini CLI
```
@./skills/scraping/SKILL.md is auto-loaded via GEMINI.md
Describe a scraping task to activate
```

### OpenCode
```
use skill tool to load scraping-skill/scraping
```

### Codex
Symlinked skills are auto-discovered. Describe a scraping task to activate.
