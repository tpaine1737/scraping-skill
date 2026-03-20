# Anti-Bot Tool Catalog

Use this reference when `anti-bot-advisor` selects a Level 2-3 tool. Each entry shows what protection it beats, install command, and a minimal code snippet.

---

## Level 2 Tools (TLS / Header Evasion)

### curl_cffi

**GitHub:** https://github.com/yifeikong/curl_cffi
**Beats:** TLS fingerprint detection, JA3/JA4 fingerprinting, basic header checks
**Install:** `pip install curl-cffi`

```python
from curl_cffi import requests as cffi_requests

session = cffi_requests.Session(impersonate="chrome110")
resp = session.get("https://example.com")
```

**Profiles:** `chrome99`, `chrome100`, `chrome101`, `chrome104`, `chrome107`, `chrome110`, `chrome116`, `firefox99`, `firefox102`, `safari15_3`, `safari15_5`, `safari17_0`

---

### tls-client

**GitHub:** https://github.com/FlorianREGAZ/Python-Tls-Client
**Beats:** TLS fingerprint detection, HTTP/2 fingerprinting
**Install:** `pip install tls-client`

```python
import tls_client

session = tls_client.Session(
    client_identifier="chrome_120",
    random_tls_extension_order=True
)
resp = session.get("https://example.com", headers={"User-Agent": "..."})
```

---

## Level 3 Tools (Full Browser Stealth)

### scrapling ⭐ (recommended first for Level 3)

**GitHub:** https://github.com/D4Vinci/Scrapling
**Beats:** Cloudflare, DataDome, basic bot detection, has built-in CAPTCHA solver
**Install:** `pip install scrapling`

```python
from scrapling import StealthyFetcher, PlayWrightFetcher

# Fast stealthy fetch (no full browser)
page = StealthyFetcher().fetch("https://example.com", headless=True)
titles = page.css("h1::text").getall()

# Full browser for heavy JS
page = PlayWrightFetcher().fetch("https://example.com", headless=False)
```

**Key feature:** Auto-adapts selectors when site structure changes. Only Level 3 tool that solves Cloudflare Turnstile interactive without a paid API (`solve_cloudflare=True`).

---

### scrapling-enhanced

**GitHub:** Local library — `/Users/batuhansedir/Desktop/scrapling-enhanced`
**Beats:** Canvas/WebGL fingerprint detection, Chromium-specific browser-type detection, same targets as standard scrapling
**Install:** `pip install -e /path/to/scrapling-enhanced`
**Does NOT bypass:** Cloudflare Turnstile interactive (use standard scrapling `solve_cloudflare=True` for that)

**Key advantage over standard scrapling:** Swaps the browser engine from Chromium to Camoufox (Firefox with C++-level fingerprint spoofing). Fingerprints applied before page JS executes — not patchable by WAF scripts. Use when a site specifically detects Chromium or Canvas fingerprints.

```python
from scrapling_enhanced import StealthyFetcher

# Drop-in replacement — same API as standard scrapling
page = StealthyFetcher.fetch("https://example.com", headless=True)
print(page.css("h1::text").get())
```

**With proxy + GeoIP alignment:**
```python
from scrapling_enhanced import StealthyFetcher, CamoufoxConfig

config = CamoufoxConfig(
    proxy={"server": "http://proxy:8080", "username": "u", "password": "p"},
    geoip=True,   # auto timezone/locale/screen from proxy IP
    rotate_fingerprint=True,
)
StealthyFetcher.configure(camoufox_config=config)
page = StealthyFetcher.fetch("https://example.com", headless=True)
```

---

### camoufox

**GitHub:** https://github.com/daijro/camoufox
**Beats:** Cloudflare, advanced browser fingerprinting, WebGL/Canvas fingerprinting
**Install:** `pip install camoufox[geoip]` then `python -m camoufox fetch`

```python
from camoufox.sync_api import Camoufox

with Camoufox(headless=True, geoip=True) as browser:
    page = browser.new_page()
    page.goto("https://example.com")
    page.wait_for_load_state("networkidle")
    content = page.content()
```

**Key feature:** Firefox-based with full fingerprint spoofing (fonts, WebGL, timezone, screen).

---

### nodriver (undetected-chrome successor)

**GitHub:** https://github.com/ultrafunkamsterdam/nodriver
**Beats:** Cloudflare, automation detection flags, CDP detection
**Install:** `pip install nodriver`

```python
import nodriver as uc
import asyncio

async def main():
    browser = await uc.start()
    tab = await browser.get("https://example.com")
    await tab.wait_for_load_state("networkidle")
    html = await tab.get_content()
    await browser.stop()
    return html

html = asyncio.run(main())
```

**Key feature:** Patches Chrome to remove all automation indicators at a lower level than Playwright.

---

### botasaurus

**GitHub:** https://github.com/omkarcloud/botasaurus
**Beats:** Most major anti-bot systems, browser fingerprinting, behavioral analysis
**Install:** `pip install botasaurus`

```python
from botasaurus.browser import browser, Driver

@browser
def scrape(driver: Driver, url: str):
    driver.get(url)
    driver.wait_for_element("body")
    return driver.page_html

results = scrape(["https://example.com"])
```

**Key feature:** Full framework with task queuing, parallel scraping, built-in stealth.

---

### DrissionPage

**GitHub:** https://github.com/g1879/DrissionPage
**Beats:** Standard bot detection, CDP fingerprinting
**Install:** `pip install drissionpage`

```python
from DrissionPage import ChromiumPage, SessionPage

# Browser mode (for JS-heavy sites)
page = ChromiumPage()
page.get("https://example.com")
elements = page.eles("css:h1")

# Session mode (fast HTTP, no browser)
session = SessionPage()
session.get("https://api.example.com/data")
data = session.json
```

**Key feature:** Seamlessly switch between browser and session mode in the same script.

---

### playwright-stealth

**GitHub:** https://github.com/AtuboDad/playwright-stealth
**Beats:** Basic Playwright detection (navigator.webdriver, Chrome runtime flags)
**Install:** `pip install playwright playwright-stealth && playwright install chromium`

```python
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync

with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page()
    stealth_sync(page)
    page.goto("https://example.com")
    content = page.content()
    browser.close()
```

---

---

## CAPTCHA Solving Services

### capsolver

**GitHub:** https://github.com/capsolver/capsolver-python
**Beats:** Cloudflare Turnstile (passive + interactive), reCAPTCHA v2/v3, hCaptcha, FunCAPTCHA, GeeTest
**Install:** `pip install capsolver`
**Pricing:** ~$0.80/1000 Turnstile solves (cheapest for CF), ~$1.50/1000 reCAPTCHA v2

```python
import capsolver, time

capsolver.api_key = "YOUR_API_KEY"

def solve_cf_turnstile(page_url: str, sitekey: str) -> str:
    solution = capsolver.solve({
        "type": "AntiTurnstileTaskProxyLess",
        "websiteURL": page_url,
        "websiteKey": sitekey,
    })
    return solution["token"]

def solve_recaptcha_v2(page_url: str, sitekey: str) -> str:
    solution = capsolver.solve({
        "type": "ReCaptchaV2TaskProxyLess",
        "websiteURL": page_url,
        "websiteKey": sitekey,
    })
    return solution["gRecaptchaResponse"]
```

**Use when:** Cloudflare Turnstile interactive checkbox / image, reCAPTCHA v2 image grids, hCaptcha.

---

### 2captcha

**GitHub:** https://github.com/2captcha/2captcha-python
**Beats:** reCAPTCHA v2/v3, hCaptcha, Cloudflare Turnstile, image CAPTCHAs
**Install:** `pip install twocaptcha-captcha`
**Pricing:** ~$1.50/1000 reCAPTCHA v2, ~$2.99/1000 Turnstile

```python
from twocaptcha import TwoCaptcha

solver = TwoCaptcha("YOUR_API_KEY")

# reCAPTCHA v2
result = solver.recaptcha(sitekey="...", url="https://example.com")
token = result["code"]

# Cloudflare Turnstile
result = solver.turnstile(sitekey="...", url="https://example.com")
token = result["code"]
```

**Use when:** You already have a 2captcha account, or capsolver doesn't support the specific CAPTCHA type.

---

## Tool Selection Guide

| Protection Type | Best Tool | Fallback |
|----------------|----------|----------|
| TLS fingerprint only | curl_cffi | tls-client |
| Header/UA check | curl_cffi + UA rotation | — |
| Cloudflare JS Challenge | camoufox | nodriver |
| Cloudflare Managed Challenge | camoufox | nodriver |
| Cloudflare Turnstile (passive) | camoufox | scrapling |
| Cloudflare Turnstile (interactive) | scrapling `solve_cloudflare=True` | capsolver |
| Canvas/WebGL fingerprint detection | scrapling-enhanced | camoufox |
| Chromium-specific browser detection | scrapling-enhanced | camoufox |
| DataDome | botasaurus | DrissionPage |
| PerimeterX | nodriver | botasaurus |
| Akamai | camoufox | nodriver |
| reCAPTCHA v2 | capsolver | 2captcha |
| reCAPTCHA v3 | behavioral simulation | capsolver |
| hCaptcha | capsolver | 2captcha |
| Custom WAF | scrapling → scrapling-enhanced → camoufox → nodriver | — |
| Need speed + stealth | DrissionPage (hybrid) | scrapling |
| Need full framework | botasaurus | — |
