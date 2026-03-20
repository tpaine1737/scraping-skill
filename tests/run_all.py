"""
Master test runner — runs all benchmarks and tests in sequence.

Usage:
  python tests/run_all.py              # everything
  python tests/run_all.py --skip anti  # skip anti-bot (needs browser installs)
  python tests/run_all.py --only bench # only parsing benchmark
"""

import sys
import argparse
import importlib
import time

SUITES = [
    ("httpbin",    "httpbin_test",  "HTTP correctness (httpbin.org)"),
    ("bench",      "benchmark",     "Parsing speed benchmark"),
    ("anti",       "anti_bot",      "Anti-bot bypass test"),
]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--skip", nargs="*", default=[], help="Suite keys to skip")
    parser.add_argument("--only", nargs="*", default=[], help="Only run these suite keys")
    args = parser.parse_args()

    print("\n" + "═"*70)
    print("  scraping-skill — Full Test Suite")
    print("═"*70)

    results = {}
    for key, module_name, label in SUITES:
        if args.only and key not in args.only:
            continue
        if key in args.skip:
            print(f"\n  ⊘ Skipped: {label}")
            continue

        print(f"\n{'─'*70}")
        print(f"  Running: {label}")
        print(f"{'─'*70}")

        t0 = time.perf_counter()
        try:
            import importlib.util, os
            spec = importlib.util.spec_from_file_location(
                module_name,
                os.path.join(os.path.dirname(__file__), f"{module_name}.py")
            )
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            mod.main()
            results[label] = ("ok", time.perf_counter() - t0)
        except SystemExit as e:
            results[label] = ("fail" if e.code else "ok", time.perf_counter() - t0)
        except Exception as e:
            print(f"\n  ✗ Suite crashed: {e}")
            results[label] = ("error", time.perf_counter() - t0)

    print("\n" + "═"*70)
    print("  Overall Results")
    print("═"*70)
    for label, (status, elapsed) in results.items():
        icon = {"ok": "✓", "fail": "✗", "error": "⚠"}[status]
        print(f"  {icon} {label:<40} {elapsed:>5.1f}s")
    print()


if __name__ == "__main__":
    main()
