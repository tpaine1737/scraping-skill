# Changelog

## [1.0.0] - 2025-03-18

### Added

- Initial release
- 4-level escalation ladder (HTTP → TLS evasion → anti-bot tools → proxy rotation)
- 3-phase workflow: Reconnaissance → URL Collection → Detail Scraping
- 13-question planning phase with optional deduplication, dry-run, cleaning, scheduling
- `/scrape <url>` slash command
- Passive skill activation on scraping-related keywords
- **8 specialized agents:**
  - `site-analyzer`: Network recon, API detection, cURL→Python→test, WAF/CDN detection, site profiles
  - `script-reviewer`: Code quality, security, anti-bot best practices report
  - `anti-bot-advisor`: Protection stack analysis, fingerprint library (save/load/rotate)
  - `pagination-detective`: Pagination type detection, filter/sort parameter mapping
  - `data-mapper`: CSS/XPath selector suggestion, JSON-LD/Schema.org detection, extraction config
  - `proxy-manager`: Health checks, rotation, geo-targeting, pool degradation alerts
  - `captcha-resolver`: Stealth → OCR → library built-ins → paid service → Bézier mouse simulation
  - `output-formatter`: Schema confirmation, 3-step cleaning pipeline, validation, 5-row preview
- Anti-bot tool catalog: scrapling, camoufox, nodriver, botasaurus, DrissionPage, playwright-stealth, curl_cffi, tls-client
- Human behavior simulation: Bézier mouse paths, natural acceleration/deceleration, micro-jitter, scroll momentum, keystroke variation
- Saveable fingerprint profiles and human behavior profiles per domain
- Site profiles (JSON + markdown) saved to `.scraping/profiles/<domain>/`
- Multi-platform support: Claude Code, Cursor, Codex, OpenCode, Gemini CLI, OpenClaw
- OpenCode JS plugin with system prompt injection and skills path registration
