# Escalation Ladder — Python Script Templates

All scripts include: retry with exponential backoff, detailed logging, user-configured rate limiting, full error handling.

---

## Level 1 — Basic HTTP

**When to use:** API found, or static HTML with no bot protection.

**Install:**
```bash
pip install requests httpx beautifulsoup4 lxml
```

### Script Template (requests + BeautifulSoup4)

```python
import requests
from bs4 import BeautifulSoup
import logging
import time
import random
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# --- Config (set from planning phase answers) ---
TARGET_URL = "https://example.com"
DELAY_MIN = 1.0   # seconds between requests
DELAY_MAX = 3.0
MAX_RETRIES = 5
OUTPUT_FILE = "output.json"

# --- Logging ---
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
log = logging.getLogger(__name__)

# --- Session with retry ---
def build_session():
    session = requests.Session()
    retry = Retry(
        total=MAX_RETRIES,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET", "POST"]
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.5",
    })
    return session

def fetch(session, url):
    log.info(f"Fetching: {url}")
    try:
        response = session.get(url, timeout=30)
        response.raise_for_status()
        log.info(f"OK {response.status_code} — {len(response.content)} bytes")
        return response
    except requests.exceptions.HTTPError as e:
        log.error(f"HTTP error {e.response.status_code}: {url}")
        raise
    except requests.exceptions.ConnectionError:
        log.error(f"Connection failed: {url}")
        raise
    except requests.exceptions.Timeout:
        log.error(f"Timeout: {url}")
        raise

def parse(html):
    soup = BeautifulSoup(html, "lxml")
    # TODO: replace with data-mapper extraction config
    return {"raw": soup.get_text()}

def main():
    session = build_session()
    response = fetch(session, TARGET_URL)
    data = parse(response.text)
    log.info(f"Extracted: {data}")
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

if __name__ == "__main__":
    main()
```

### Auth Layer (add when auth required)

```python
# username/password login
def login(session, login_url, username, password):
    resp = session.post(login_url, data={"username": username, "password": password})
    resp.raise_for_status()
    log.info("Login successful")
    return session

# API key header
session.headers.update({"Authorization": f"Bearer {API_KEY}"})

# Cookie-based (load from browser export)
import json
with open("cookies.json") as f:
    for cookie in json.load(f):
        session.cookies.set(cookie["name"], cookie["value"])
```

### Pagination Loop (add when paginated)

```python
# Page-number pagination
def scrape_all_pages(session, base_url):
    results = []
    page = 1
    while True:
        url = f"{base_url}?page={page}"
        resp = fetch(session, url)
        items = parse(resp.text)
        if not items:
            log.info(f"No more items at page {page}, stopping")
            break
        results.extend(items)
        log.info(f"Page {page}: {len(items)} items (total: {len(results)})")
        page += 1
        time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
    return results

# Cursor-based pagination
def scrape_cursor_pages(session, base_url):
    results = []
    cursor = None
    while True:
        params = {"cursor": cursor} if cursor else {}
        resp = fetch(session, base_url, params=params)
        data = resp.json()
        results.extend(data["items"])
        cursor = data.get("next_cursor")
        if not cursor:
            break
        time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
    return results
```

---

## Level 2 — TLS Fingerprint Evasion

**When to use:** Level 1 returns 403/blocked; site checks TLS fingerprint or browser headers.

**Install:**
```bash
pip install curl-cffi tls-client fake-useragent
```

### Script Template (curl_cffi)

```python
from curl_cffi import requests as cffi_requests
from fake_useragent import UserAgent
import logging
import time
import random

log = logging.getLogger(__name__)
ua = UserAgent()

TARGET_URL = "https://example.com"
DELAY_MIN = 1.5
DELAY_MAX = 4.0
# Impersonate a real browser TLS profile
# Options: chrome110, chrome107, chrome104, firefox102, safari15_3, safari15_5
TLS_PROFILE = "chrome110"

def build_session():
    session = cffi_requests.Session(impersonate=TLS_PROFILE)
    session.headers.update({
        "User-Agent": ua.random,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
        "Accept-Encoding": "gzip, deflate, br",
        "DNT": "1",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
    })
    return session

def fetch(session, url, retries=5):
    for attempt in range(retries):
        try:
            log.info(f"Fetching (attempt {attempt+1}): {url}")
            resp = session.get(url, timeout=30)
            if resp.status_code == 200:
                log.info(f"OK — {len(resp.content)} bytes")
                return resp
            elif resp.status_code == 429:
                wait = (2 ** attempt) + random.uniform(0, 1)
                log.warning(f"Rate limited. Waiting {wait:.1f}s")
                time.sleep(wait)
                # Rotate UA on retry
                session.headers.update({"User-Agent": ua.random})
            else:
                log.error(f"Status {resp.status_code}: {url}")
                raise Exception(f"HTTP {resp.status_code}")
        except Exception as e:
            if attempt == retries - 1:
                raise
            wait = (2 ** attempt) + random.uniform(0, 1)
            log.warning(f"Error: {e}. Retrying in {wait:.1f}s")
            time.sleep(wait)

def main():
    session = build_session()
    resp = fetch(session, TARGET_URL)
    log.info(f"Content length: {len(resp.text)}")
    time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))

if __name__ == "__main__":
    main()
```

---

## Level 3 — Advanced Anti-Bot Tools

**When to use:** Level 2 blocked; Cloudflare JS Challenge, DataDome, PerimeterX, or similar present.

See `anti-bot-catalog.md` for tool selection per protection type.

**Install (choose one based on anti-bot-advisor recommendation):**
```bash
pip install scrapling                        # Fast + smart, only tool with built-in CF Turnstile solver
pip install -e /path/to/scrapling-enhanced   # Firefox engine variant — beats canvas/WebGL fingerprinting
pip install camoufox[geoip]                  # Firefox fingerprint spoofing (direct Playwright API)
pip install nodriver                         # Undetected Chrome (⚠ Python 3.14 incompatible)
pip install botasaurus                       # Full anti-detect browser framework
pip install drissionpage                     # Hybrid requests + browser
pip install playwright-stealth               # Stealth patches for Playwright
```

**Prefer `scrapling-enhanced` over standard `scrapling` when:**
- Site detects Chromium-specific fingerprints (canvas hash, WebGL vendor string)
- Firefox user-agent fits the target better than Chrome
- Per-session identity rotation needed (`rotate_fingerprint=True` in CamoufoxConfig)

**Use standard `scrapling` (not scrapling-enhanced) for Cloudflare Turnstile** — `solve_cloudflare=True` only works in the Chromium/Patchright engine.

### Template: scrapling

```python
from scrapling import Fetcher, StealthyFetcher, PlayWrightFetcher
import logging

log = logging.getLogger(__name__)
TARGET_URL = "https://example.com"

# Try stealthy fetcher first
fetcher = StealthyFetcher()

def fetch(url, retries=3):
    for attempt in range(retries):
        try:
            log.info(f"Fetching with scrapling (attempt {attempt+1}): {url}")
            page = fetcher.fetch(url)
            log.info(f"OK — {len(page.content)} bytes")
            return page
        except Exception as e:
            log.error(f"Error: {e}")
            if attempt == retries - 1:
                raise

page = fetch(TARGET_URL)
# Extract with CSS selectors
titles = page.css("h1::text").getall()
```

### Template: scrapling-enhanced (Firefox engine)

```python
from scrapling_enhanced import StealthyFetcher

# Drop-in replacement for scrapling.StealthyFetcher — same API, Firefox engine
page = StealthyFetcher.fetch("https://example.com", headless=True)
titles = page.css("h1::text").getall()

# Note: do NOT use solve_cloudflare=True with scrapling-enhanced
# Use standard scrapling for Cloudflare Turnstile interactive
```

### Template: camoufox

```python
from camoufox.sync_api import Camoufox
import logging

log = logging.getLogger(__name__)

with Camoufox(headless=True) as browser:
    page = browser.new_page()
    log.info(f"Navigating to {TARGET_URL}")
    page.goto(TARGET_URL)
    page.wait_for_load_state("networkidle")
    content = page.content()
    log.info(f"Got {len(content)} bytes")
```

### Template: nodriver

```python
import nodriver as uc
import asyncio
import logging

log = logging.getLogger(__name__)

async def main():
    browser = await uc.start()
    page = await browser.get(TARGET_URL)
    await page.wait_for_load_state("networkidle")
    content = await page.get_content()
    log.info(f"Got {len(content)} bytes")
    await browser.stop()

asyncio.run(main())
```

---

## Level 4 — Proxy Rotation

**When to use:** IP is blocked or rate-limited; add proxy layer to current Level 1-3 approach.

Invoke `proxy-manager` agent to set up proxy pool first.

### Add to Level 1 (requests)

```python
import itertools

proxies_list = [
    "http://user:pass@proxy1:port",
    "http://user:pass@proxy2:port",
]
proxy_cycle = itertools.cycle(proxies_list)

def fetch_with_proxy(session, url):
    proxy = next(proxy_cycle)
    log.info(f"Using proxy: {proxy.split('@')[-1]}")
    try:
        resp = session.get(url, proxies={"http": proxy, "https": proxy}, timeout=30)
        resp.raise_for_status()
        return resp
    except Exception as e:
        log.warning(f"Proxy {proxy} failed: {e}")
        raise
```

### Add to Level 2 (curl_cffi)

```python
proxy = next(proxy_cycle)
resp = session.get(url, proxies={"https": proxy}, timeout=30)
```

### Add to Level 3 (camoufox)

```python
with Camoufox(headless=True, proxy={"server": "http://proxy:port", "username": "user", "password": "pass"}) as browser:
    page = browser.new_page()
    page.goto(TARGET_URL)
```

### Health Check Before Use

```python
def check_proxy(proxy_url, test_url="https://httpbin.org/ip", timeout=10):
    try:
        resp = requests.get(test_url, proxies={"https": proxy_url}, timeout=timeout)
        return resp.status_code == 200
    except:
        return False

healthy_proxies = [p for p in proxies_list if check_proxy(p)]
log.info(f"Healthy proxies: {len(healthy_proxies)}/{len(proxies_list)}")
```
