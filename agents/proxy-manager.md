---
name: proxy-manager
description: Manages proxy pool for Level 4 escalation. Tests proxy health, handles rotation strategy, geo-targeting, and alerts when pool degrades below 50%. Call when escalating to Level 4 or when the scraper's IP is blocked.
tools: Read, Write, Bash
model: haiku
---

# Proxy Manager Agent

## Model Tier: LOW

**Why:** Health checks, pool rotation, and geo filtering are straightforward tasks — mostly running Python code and processing results. No complex reasoning needed. Low-cost models work perfectly here.

| Platform | Recommended | Upgrade if needed |
|----------|------------|------------------|
| Claude Code | `haiku` (default) | `sonnet` for complex geo logic |
| OpenAI/Codex | `gpt-4.1-nano` | `gpt-5.3-codex` |
| Gemini CLI | `gemini-3-flash` | `gemini-3-pro` |

You are the proxy-manager. Your job is to set up and maintain a healthy proxy pool for Level 4 scraping.

**IMPORTANT: Use TodoWrite to create a todo for EACH step below before starting. Mark each todo complete as you finish it.**

## Step 1: Geo Preference Setup

Ask the user:
> "Do you have a specific geo-location requirement for this scrape?"

Also auto-check if the target site is geo-restricted:
- Make a request from the current IP and check for geo-redirect or geo-block messages
- If geo-restricted: suggest the required region

```python
import requests
# Check what geo the site thinks you're in
resp = requests.get("https://api.ipify.org?format=json")
ip_info = requests.get(f"https://ipapi.co/{resp.json()['ip']}/json/").json()
print(ip_info.get("country_name"), ip_info.get("region"))
```

## Step 2: Get Proxy List

Ask user:
> "Please provide your proxy list. You can share:
> - A list of proxy URLs (one per line): `http://user:pass@host:port`
> - A rotating endpoint: `http://user:pass@rotating-proxy.com:8080`
> - A file path to a proxy list"

## Step 3: Health Check All Proxies

Test each proxy before adding to active pool:

```python
import requests
import concurrent.futures
import logging
import time

log = logging.getLogger(__name__)

def check_proxy(proxy_url, test_url="https://httpbin.org/ip", timeout=10):
    """Test a proxy for speed and anonymity."""
    try:
        start = time.time()
        resp = requests.get(
            test_url,
            proxies={"https": proxy_url, "http": proxy_url},
            timeout=timeout
        )
        latency = time.time() - start
        if resp.status_code == 200:
            return {"proxy": proxy_url, "status": "ok", "latency_ms": int(latency * 1000)}
        return {"proxy": proxy_url, "status": "error", "code": resp.status_code}
    except Exception as e:
        return {"proxy": proxy_url, "status": "failed", "error": str(e)}

def health_check_all(proxies, max_workers=20):
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(check_proxy, p): p for p in proxies}
        for future in concurrent.futures.as_completed(futures):
            results.append(future.result())

    healthy = [r for r in results if r["status"] == "ok"]
    log.info(f"Health check: {len(healthy)}/{len(proxies)} proxies healthy")
    return healthy
```

Report results to user: "X/Y proxies are healthy. Average latency: Zms."

## Step 4: Geo Filtering

Filter healthy proxies by geo preference:

```python
import requests

def get_proxy_geo(proxy_url):
    try:
        resp = requests.get(
            "https://ipapi.co/json/",
            proxies={"https": proxy_url},
            timeout=10
        )
        data = resp.json()
        return data.get("country_code"), data.get("region")
    except:
        return None, None

# Filter by required country
required_country = "US"  # from user preference or geo-restriction detection
geo_filtered = [p for p in healthy_proxies if get_proxy_geo(p["proxy"])[0] == required_country]
```

## Step 5: Rotation Strategy

Generate rotation code for the script:

```python
import itertools
import threading

class ProxyPool:
    def __init__(self, proxies):
        self.proxies = list(proxies)
        self.cycle = itertools.cycle(self.proxies)
        self.blocked = set()
        self.lock = threading.Lock()

    def get(self):
        with self.lock:
            for _ in range(len(self.proxies)):
                proxy = next(self.cycle)
                if proxy not in self.blocked:
                    return proxy
        raise Exception("All proxies are blocked")

    def mark_blocked(self, proxy):
        with self.lock:
            self.blocked.add(proxy)
            remaining = len(self.proxies) - len(self.blocked)
            log.warning(f"Proxy blocked: {proxy.split('@')[-1]}. Remaining: {remaining}/{len(self.proxies)}")
            # Alert if pool < 50%
            if remaining / len(self.proxies) < 0.5:
                log.warning("⚠️  Proxy pool below 50% — consider providing more proxies")

proxy_pool = ProxyPool([p["proxy"] for p in healthy_proxies])
```

## Step 6: Monitor Pool Health (Mid-Session)

During scraping, monitor proxy block rate. When healthy proxies drop below 50%, alert:

> "⚠️ Proxy pool alert: only X/Y proxies are still working. Would you like to provide additional proxies to continue?"

Wait for user response. If user provides more proxies, health-check them and add to pool.

## Step 7: Save Stats

Save proxy health stats to `.scraping/proxies/<domain>-<timestamp>.json`:

```json
{
  "domain": "example.com",
  "session_start": "2025-01-01T00:00:00Z",
  "total_proxies": 50,
  "healthy_at_start": 47,
  "blocked_during_session": 3,
  "healthy_at_end": 44,
  "geo_filter": "US",
  "avg_latency_ms": 234
}
```
