"""
Anti-bot bypass test — mirrors botasaurus/bot_detection_tests.py methodology.

Tests each escalation level against the standard anti-bot detection sites
used across the ecosystem. Reports pass/fail per site per tool.

Sites (same as botasaurus, undetected-chromedriver ecosystem):
  - browserscan.net/bot-detection       general fingerprint detection
  - fingerprint.com/products/bot-detection  fingerprint.js
  - nopecha.com/demo/cloudflare         Cloudflare WAF
  - books.toscrape.com                  clean site — all tools should pass
  - httpbin.org/headers                 header inspection

Metrics (same as mateuszbuda/webscraping-benchmark):
  - success / blocked / error counts
  - avg response time (ms)
"""

import time
import sys
import json
from dataclasses import dataclass

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
}

TEST_SITES = {
    "books.toscrape.com":        "https://books.toscrape.com/index.html",
    "quotes.toscrape.com":       "https://quotes.toscrape.com/",
    "httpbin /headers":          "https://httpbin.org/headers",
    "httpbin /status/200":       "https://httpbin.org/status/200",
    "browserscan bot-detect":    "https://www.browserscan.net/bot-detection",
    "nopecha cloudflare demo":   "https://nopecha.com/demo/cloudflare",
}

BLOCK_SIGNALS = [
    "just a moment", "checking your browser",
    "access denied", "403 forbidden",
    "automated access", "bot detected", "datadome", "perimeterx",
    "please verify you are human", "challenge-platform",
    "enable javascript and cookies",
]

@dataclass
class TestResult:
    tool:     str
    site:     str
    status:   str   # "pass" | "blocked" | "error"
    code:     int
    time_ms:  float
    note:     str = ""


def detect_block(text: str, code: int) -> bool:
    if code in (403, 429, 503):
        return True
    low = text.lower()
    return any(sig in low for sig in BLOCK_SIGNALS)


# ── Level 1: requests ─────────────────────────────────────────────────────────
def test_requests(url: str) -> tuple[int, str, float]:
    import requests
    t0 = time.perf_counter()
    try:
        r = requests.get(url, headers=HEADERS, timeout=15, allow_redirects=True)
        ms = (time.perf_counter() - t0) * 1000
        return r.status_code, r.text[:2000], ms
    except Exception as e:
        return 0, str(e), (time.perf_counter() - t0) * 1000


# ── Level 2: curl_cffi ────────────────────────────────────────────────────────
def test_curl_cffi(url: str) -> tuple[int, str, float]:
    from curl_cffi import requests as cffi_requests
    t0 = time.perf_counter()
    try:
        r = cffi_requests.get(url, headers=HEADERS, timeout=15, impersonate="chrome120")
        ms = (time.perf_counter() - t0) * 1000
        return r.status_code, r.text[:2000], ms
    except Exception as e:
        return 0, str(e), (time.perf_counter() - t0) * 1000


# ── Level 3: scrapling ────────────────────────────────────────────────────────
def test_scrapling(url: str) -> tuple[int, str, float]:
    from scrapling import StealthyFetcher
    t0 = time.perf_counter()
    try:
        page = StealthyFetcher.fetch(url, headless=True, network_idle=True)
        ms = (time.perf_counter() - t0) * 1000
        return 200 if page else 0, str(page.html_content[:2000]) if page else "", ms
    except Exception as e:
        return 0, str(e), (time.perf_counter() - t0) * 1000


# ── Level 3: scrapling + solve_cloudflare (only on CF site) ───────────────────
def test_scrapling_cf(url: str) -> tuple[int, str, float]:
    from scrapling import StealthyFetcher
    t0 = time.perf_counter()
    try:
        use_cf = (url == "https://nopecha.com/demo/cloudflare")
        page = StealthyFetcher.fetch(url, headless=True, solve_cloudflare=use_cf, network_idle=True)
        ms = (time.perf_counter() - t0) * 1000
        return 200 if page else 0, str(page.html_content[:2000]) if page else "", ms
    except Exception as e:
        return 0, str(e), (time.perf_counter() - t0) * 1000


CF_URL = "https://nopecha.com/demo/cloudflare"

# ── Level 3: scrapling-enhanced (Firefox engine, no CamoufoxConfig — avoids fingerprint conflict) ──
def test_scrapling_enhanced(url: str) -> tuple[int, str, float]:
    try:
        from scrapling_enhanced import StealthyFetcher
    except ImportError as e:
        raise ImportError(f"scrapling-enhanced not installed. {e}")
    t0 = time.perf_counter()
    try:
        # No network_idle — Firefox keeps background connections longer than Chrome
        page = StealthyFetcher.fetch(url, headless=True)
        ms = (time.perf_counter() - t0) * 1000
        return 200 if page else 0, str(page.html_content[:2000]) if page else "", ms
    except Exception as e:
        return 0, str(e), (time.perf_counter() - t0) * 1000


# ── Level 3: scrapling-enhanced + solve_cloudflare (only on CF site) ─────────
def test_scrapling_enhanced_cf(url: str) -> tuple[int, str, float]:
    try:
        from scrapling_enhanced import StealthyFetcher
    except ImportError as e:
        raise ImportError(f"scrapling-enhanced not installed. {e}")
    t0 = time.perf_counter()
    try:
        use_cf = (url == CF_URL)
        page = StealthyFetcher.fetch(url, headless=True, solve_cloudflare=use_cf)
        ms = (time.perf_counter() - t0) * 1000
        return 200 if page else 0, str(page.html_content[:2000]) if page else "", ms
    except Exception as e:
        return 0, str(e), (time.perf_counter() - t0) * 1000


# ── Level 3: camoufox ────────────────────────────────────────────────────────
def test_camoufox(url: str) -> tuple[int, str, float]:
    from camoufox.sync_api import Camoufox
    t0 = time.perf_counter()
    try:
        with Camoufox(headless=True) as browser:
            page = browser.new_page()
            resp = page.goto(url, timeout=30000)
            html = page.content()
            code = resp.status if resp else 200
            ms = (time.perf_counter() - t0) * 1000
            return code, html[:2000], ms
    except Exception as e:
        return 0, str(e), (time.perf_counter() - t0) * 1000


# ── Level 3: nodriver ────────────────────────────────────────────────────────
def test_nodriver(url: str) -> tuple[int, str, float]:
    # nodriver has a known syntax error on Python 3.14 (non-UTF-8 char in cdp/network.py)
    raise ImportError("nodriver incompatible with Python 3.14 — skipped")


TOOLS = {
    "Level 1 — requests":              test_requests,
    "Level 2 — curl_cffi":             test_curl_cffi,
    "Level 3 — scrapling":             test_scrapling,
    "Level 3 — scrapling+cf":          test_scrapling_cf,
    "Level 3 — scrapling-enhanced":    test_scrapling_enhanced,
    "Level 3 — scrapling-enhanced+cf": test_scrapling_enhanced_cf,
    "Level 3 — camoufox":              test_camoufox,
    "Level 3 — nodriver":              test_nodriver,
}


# ── Runner ────────────────────────────────────────────────────────────────────
def run_tool(tool_name: str, fn, sites: dict) -> list[TestResult]:
    results = []
    for site_name, url in sites.items():
        print(f"    {tool_name:<25} → {site_name:<30}", end=" ", flush=True)
        code, body, ms = fn(url)
        if code == 0:
            status = "error"
            note = body[:60]
        elif detect_block(body, code):
            status = "blocked"
            note = f"HTTP {code}"
        else:
            status = "pass"
            note = f"HTTP {code}"
        icon = {"pass": "✓", "blocked": "✗", "error": "⚠"}[status]
        print(f"{icon} {status:<8} {ms:>7.0f}ms  {note}")
        results.append(TestResult(tool_name, site_name, status, code, ms, note))
    return results


# ── Summary table ─────────────────────────────────────────────────────────────
def print_summary(all_results: list[TestResult]):
    tools = list(dict.fromkeys(r.tool for r in all_results))
    sites = list(dict.fromkeys(r.site for r in all_results))
    w = max(len(t) for t in tools)

    print(f"\n{'─'*70}")
    print("  Summary")
    print(f"{'─'*70}")

    # header
    sw = max(len(s) for s in sites)
    print(f"  {'Tool':<{w}}", end="")
    for s in sites:
        print(f"  {s[:12]:>12}", end="")
    print(f"  {'Pass':>6}  {'Blocked':>8}  {'Error':>6}")
    print(f"  {'-'*w}", end="")
    for _ in sites:
        print(f"  {'─'*12}", end="")
    print(f"  {'─'*6}  {'─'*8}  {'─'*6}")

    for tool in tools:
        tool_results = [r for r in all_results if r.tool == tool]
        by_site = {r.site: r for r in tool_results}
        passes  = sum(1 for r in tool_results if r.status == "pass")
        blocked = sum(1 for r in tool_results if r.status == "blocked")
        errors  = sum(1 for r in tool_results if r.status == "error")
        print(f"  {tool:<{w}}", end="")
        for s in sites:
            r = by_site.get(s)
            icon = {"pass": "✓", "blocked": "✗", "error": "⚠"}.get(r.status if r else "error", "?")
            print(f"  {icon:>12}", end="")
        print(f"  {passes:>6}  {blocked:>8}  {errors:>6}")

    print()

    # cost-efficiency (avg ms for passing requests — mirrors mateuszbuda metric)
    print("  Avg response time (passing requests only):")
    for tool in tools:
        passing = [r for r in all_results if r.tool == tool and r.status == "pass"]
        if passing:
            avg = sum(r.time_ms for r in passing) / len(passing)
            print(f"    {tool:<{w}}  {avg:>8.0f}ms avg")
        else:
            print(f"    {tool:<{w}}  no passing requests")
    print()


# ── Main ──────────────────────────────────────────────────────────────────────
def main(levels: list[str] | None = None):
    print("\n🛡  scraping-skill — Anti-Bot Bypass Test")
    print("   Sites: same as botasaurus + undetected-chromedriver ecosystem")
    print("   Metrics: success/blocked/error counts + avg response time\n")

    selected = {k: v for k, v in TOOLS.items()
                if levels is None or any(l.lower() in k.lower() for l in levels)}

    if not selected:
        print(f"No matching tools for levels: {levels}")
        sys.exit(1)

    all_results = []
    for tool_name, fn in selected.items():
        print(f"\n  [{tool_name}]")
        try:
            results = run_tool(tool_name, fn, TEST_SITES)
            all_results.extend(results)
        except ImportError as e:
            print(f"    ⚠ Skipped — missing dependency: {e}")

    if all_results:
        print_summary(all_results)


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Anti-bot bypass test")
    parser.add_argument("--levels", nargs="*", help="Filter by level: 1, 2, 3")
    args = parser.parse_args()
    main(args.levels)
