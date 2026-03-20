"""
HTTP correctness tests against httpbin.org — mirrors scrapling's pytest_httpbin approach.

Tests that Level 1 (requests) correctly handles:
  - GET / POST / PUT / DELETE
  - Status codes: 200, 404, 429, 500, 503
  - Redirects
  - Cookies
  - Custom headers passthrough
  - Timeouts
  - Delay responses

Run: python tests/httpbin_test.py
"""

import sys
import requests
import time

BASE    = "https://httpbin.org"
HEADERS = {
    "User-Agent": "Mozilla/5.0 scraping-skill-test/1.0",
    "X-Test-Header": "scraping-skill",
}
PASS, FAIL = 0, 0


def check(label: str, condition: bool, detail: str = ""):
    global PASS, FAIL
    icon = "✓" if condition else "✗"
    print(f"  {icon} {label}", f"— {detail}" if detail else "")
    if condition:
        PASS += 1
    else:
        FAIL += 1


def test_methods():
    print("\n  [HTTP Methods]")
    for method, fn in [("GET", requests.get), ("POST", requests.post),
                       ("PUT", requests.put), ("DELETE", requests.delete)]:
        r = fn(f"{BASE}/{method.lower()}", headers=HEADERS, timeout=10)
        check(f"{method} {BASE}/{method.lower()}", r.status_code == 200, f"HTTP {r.status_code}")


def test_status_codes():
    print("\n  [Status Codes]")
    for code in [200, 301, 404, 500, 503]:
        try:
            r = requests.get(f"{BASE}/status/{code}", headers=HEADERS,
                             timeout=10, allow_redirects=False)
            check(f"status/{code}", r.status_code == code, f"HTTP {r.status_code}")
        except Exception as e:
            check(f"status/{code}", False, str(e))


def test_headers():
    print("\n  [Header Passthrough]")
    r = requests.get(f"{BASE}/headers", headers=HEADERS, timeout=10)
    data = r.json()
    sent = data.get("headers", {})
    check("User-Agent forwarded",    "User-Agent" in sent)
    check("X-Test-Header forwarded", sent.get("X-Test-Header") == "scraping-skill")


def test_cookies():
    print("\n  [Cookies]")
    session = requests.Session()
    session.headers.update(HEADERS)
    r = session.get(f"{BASE}/cookies/set/scraping_skill/test", timeout=10)
    check("cookie set via redirect", "scraping_skill" in session.cookies)
    r2 = session.get(f"{BASE}/cookies", timeout=10)
    cookies = r2.json().get("cookies", {})
    check("cookie persisted in session", cookies.get("scraping_skill") == "test")


def test_delay():
    print("\n  [Delay / Timeout]")
    t0 = time.perf_counter()
    r = requests.get(f"{BASE}/delay/2", headers=HEADERS, timeout=10)
    elapsed = time.perf_counter() - t0
    check("delay/2 responds in ~2s", 1.8 <= elapsed <= 5.0, f"{elapsed:.2f}s")

    try:
        requests.get(f"{BASE}/delay/5", headers=HEADERS, timeout=2)
        check("timeout raises on delay/5 with timeout=2", False, "should have timed out")
    except requests.exceptions.Timeout:
        check("timeout raises on delay/5 with timeout=2", True, "Timeout raised correctly")


def test_json():
    print("\n  [JSON body]")
    payload = {"tool": "scraping-skill", "level": 1}
    r = requests.post(f"{BASE}/post", json=payload, headers=HEADERS, timeout=10)
    data = r.json()
    check("POST JSON body echoed back", data.get("json") == payload, str(data.get("json")))


def main():
    print("\n🔧 scraping-skill — HTTP Correctness Tests (httpbin.org)")
    print("   Mirrors scrapling pytest_httpbin test approach\n")

    test_methods()
    test_status_codes()
    test_headers()
    test_cookies()
    test_delay()
    test_json()

    total = PASS + FAIL
    print(f"\n{'─'*50}")
    print(f"  Results: {PASS}/{total} passed", "✓" if FAIL == 0 else f"— {FAIL} failed ✗")
    print()
    sys.exit(0 if FAIL == 0 else 1)


if __name__ == "__main__":
    main()
