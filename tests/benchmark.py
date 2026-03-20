"""
Parsing speed benchmark — mirrors scrapling/benchmarks.py methodology.

Compares Level 1 parsing libraries against the same test sites used
by scrapling, selectolax, and the broader ecosystem:
  - books.toscrape.com  (standard HTML, 1000 books, paginated)
  - quotes.toscrape.com (standard HTML, simple structure)

Metrics: avg execution time (ms), min/max, ratio vs fastest.
Method:  100 iterations, 2-iteration warm-up, timeit.repeat().
"""

import timeit
import statistics
import sys
import time
import requests
from dataclasses import dataclass, field
from typing import Callable

# ── Config ────────────────────────────────────────────────────────────────────
ITERATIONS   = 100
WARMUP       = 2
TEST_SITES   = {
    "books.toscrape.com": "https://books.toscrape.com/index.html",
    "quotes.toscrape.com": "https://quotes.toscrape.com/",
}
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                  "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# ── Fetch HTML once, reuse for all parsers ────────────────────────────────────
def fetch(url: str) -> bytes:
    resp = requests.get(url, headers=HEADERS, timeout=15)
    resp.raise_for_status()
    return resp.content

# ── Parser implementations ────────────────────────────────────────────────────
def parse_bs4_lxml(html: bytes) -> int:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "lxml")
    return len(soup.find_all("article"))

def parse_bs4_html(html: bytes) -> int:
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(html, "html.parser")
    return len(soup.find_all("article"))

def parse_lxml_raw(html: bytes) -> int:
    from lxml import etree
    tree = etree.HTML(html)
    return len(tree.cssselect("article")) if hasattr(tree, "cssselect") else len(tree.findall(".//article"))

def parse_lxml_cssselect(html: bytes) -> int:
    from lxml import etree
    from lxml.cssselect import CSSSelector
    tree = etree.HTML(html)
    sel = CSSSelector("article")
    return len(sel(tree))

def parse_selectolax(html: bytes) -> int:
    from selectolax.parser import HTMLParser
    tree = HTMLParser(html)
    return len(tree.css("article"))

def parse_parsel(html: bytes) -> int:
    import parsel
    sel = parsel.Selector(text=html.decode("utf-8", errors="replace"))
    return len(sel.css("article").getall())

PARSERS = {
    "bs4 + lxml":        parse_bs4_lxml,
    "bs4 + html.parser": parse_bs4_html,
    "lxml raw":          parse_lxml_raw,
    "lxml + cssselect":  parse_lxml_cssselect,
    "selectolax":        parse_selectolax,
    "parsel/scrapy":     parse_parsel,
}

# ── Benchmark runner ──────────────────────────────────────────────────────────
@dataclass
class Result:
    name:  str
    avg:   float
    mn:    float
    mx:    float
    count: int
    error: str = ""

def benchmark(name: str, fn: Callable, html: bytes) -> Result:
    # warm-up
    for _ in range(WARMUP):
        try:
            fn(html)
        except Exception:
            pass

    times = []
    for _ in range(ITERATIONS):
        t0 = time.perf_counter()
        try:
            count = fn(html)
        except Exception as e:
            return Result(name, 0, 0, 0, 0, error=str(e))
        times.append((time.perf_counter() - t0) * 1000)

    return Result(
        name=name,
        avg=statistics.mean(times),
        mn=min(times),
        mx=max(times),
        count=count,
    )

# ── Pretty printer ────────────────────────────────────────────────────────────
def print_table(results: list[Result], site: str):
    best = min(r.avg for r in results if not r.error) or 1
    w = max(len(r.name) for r in results)

    print(f"\n{'─'*70}")
    print(f"  {site}  ({ITERATIONS} iterations, {WARMUP} warm-up)")
    print(f"{'─'*70}")
    print(f"  {'Library':<{w}}  {'Avg (ms)':>10}  {'Min':>8}  {'Max':>8}  {'Ratio':>7}  {'Items':>6}")
    print(f"  {'-'*w}  {'-'*10}  {'-'*8}  {'-'*8}  {'-'*7}  {'-'*6}")

    for r in sorted(results, key=lambda x: x.avg if not x.error else 9999):
        if r.error:
            print(f"  {r.name:<{w}}  {'ERROR':>10}  {r.error[:40]}")
            continue
        ratio = r.avg / best
        marker = " ◀ fastest" if ratio < 1.01 else ""
        print(f"  {r.name:<{w}}  {r.avg:>10.2f}  {r.mn:>8.2f}  {r.mx:>8.2f}  {ratio:>6.2f}x{marker}")
    print()

# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    print("\n🔬 scraping-skill — Parsing Speed Benchmark")
    print(f"   Methodology: {ITERATIONS} iterations + {WARMUP} warm-up (mirrors scrapling/benchmarks.py)\n")

    for site_name, url in TEST_SITES.items():
        print(f"  Fetching {url} ...", end=" ", flush=True)
        try:
            html = fetch(url)
            print(f"OK ({len(html):,} bytes)")
        except Exception as e:
            print(f"FAILED: {e}")
            continue

        results = []
        for lib_name, fn in PARSERS.items():
            print(f"    benchmarking {lib_name:<20}", end="\r", flush=True)
            results.append(benchmark(lib_name, fn, html))

        print_table(results, site_name)

if __name__ == "__main__":
    main()
