# Scraping Decision Tree

Use this flowchart after `site-analyzer` completes reconnaissance. Evaluate factors in order — stop at the first match.

---

## Factor 1: API Available?

```
site-analyzer found JSON API endpoint?
├── YES → Level 1 (requests + JSON)
│         - Convert captured cURL → Python
│         - Test endpoint live
│         - If working: confirm with user, use this approach
│         - Skip all other factors for method selection
└── NO  → Continue to Factor 2
```

**Agent:** `site-analyzer` handles API detection automatically.
**Reference:** `api-detection.md` for detection techniques and script template.

---

## Factor 2: JavaScript Rendering

```
Does page content load without JavaScript?
├── YES (static HTML) → Level 1 (requests + BeautifulSoup4)
│                        - Direct HTTP fetch, parse with BS4
│                        - Fast, lightweight, no browser needed
└── NO (JS-rendered SPA) → Level 2 or 3
                            - Need browser automation
                            - Continue to Factor 4 (anti-bot check first)
```

**Detection signals:**
- Response HTML has `<div id="root"></div>` or minimal content → JS-rendered
- Response HTML has full text content → static
- Check with: `curl -s <url> | grep -c "<p>"` (low count = JS-rendered)

---

## Factor 3: Authentication Required

```
Does the site require login?
├── NO  → Continue with chosen approach
└── YES → Add auth layer to current approach:
          - username/password → requests.Session() + login POST
          - API key → Authorization header or query param
          - OAuth/token → token refresh flow
          - Cookie-based → load cookies from browser export
```

**Auth adds to, not replaces, the chosen level.**
See `escalation-ladder.md` → Auth Layer section for templates.

---

## Factor 4: Anti-Bot Protections

```
Site returns 403 / CAPTCHA / bot detection page?
├── NO  → Use approach from Factor 1-2
└── YES → What type?
          ├── TLS fingerprint check only → Level 2 (curl_cffi or tls-client)
          ├── Header/UA check only      → Level 2 (UA rotation + realistic headers)
          ├── Cloudflare Challenge      → Level 3 (camoufox or nodriver)
          ├── DataDome                  → Level 3 (botasaurus or DrissionPage)
          ├── PerimeterX / Akamai       → Level 3 (nodriver + stealth)
          └── Custom WAF               → Level 3 + invoke anti-bot-advisor
```

**Agent:** Always invoke `anti-bot-advisor` when anti-bot is detected.
**Reference:** `anti-bot-catalog.md` for tool selection guide.

---

## Factor 5: Data Volume

```
How much data?
├── Single page      → No extra logic needed
├── Paginated results → Add pagination loop (invoke pagination-detective)
│                       - page-number: ?page=N until empty
│                       - cursor-based: extract next_cursor from response
│                       - offset: ?offset=N&limit=M
│                       - infinite scroll: scroll + wait + extract in browser
│                       - load-more button: click button repeatedly in browser
└── Full site crawl  → Add recursive URL discovery + queue
                       - Start from sitemap.xml if available
                       - BFS crawl with visited set
                       - Respect robots.txt (optional, ask user)
```

**Agent:** Invoke `pagination-detective` for phases 2+ (URL collection).

---

## Factor 6: Speed vs Reliability

```
User priority: speed or reliability?
├── Speed       → Lower retry count (2-3), shorter delays, higher concurrency
│                 asyncio + httpx for Level 1, headless=True + no images for Level 3
└── Reliability → Higher retry count (5+), exponential backoff, lower concurrency
                  Add jitter to delays, rotate UA/fingerprint on each retry
```

---

## Quick Reference Table

| Situation | Start Level | Agent to Invoke |
|-----------|------------|----------------|
| Public API found | 1 (JSON) | site-analyzer |
| Static HTML, no protection | 1 (BS4) | data-mapper |
| JS-rendered, no protection | 3 (playwright-stealth) | anti-bot-advisor |
| Cloudflare JS Challenge | 3 (camoufox/nodriver) | anti-bot-advisor |
| DataDome | 3 (botasaurus/DrissionPage) | anti-bot-advisor |
| TLS fingerprint only | 2 (curl_cffi) | anti-bot-advisor |
| IP blocked | 4 (proxies) | proxy-manager |
| CAPTCHA encountered | current + CAPTCHA layer | captcha-resolver |
| Paginated listing | current + pagination loop | pagination-detective |
