# Output Formats & Save Patterns

Use this reference when `output-formatter` generates the save/send code. Ask the user which format they prefer during the planning phase.

---

## Raw (stdout)

```python
import pprint
pprint.pprint(data)
```

---

## JSON

```python
import json

def save_json(data, filename="output.json"):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(data)} records to {filename}")

save_json(results)
```

---

## CSV

```python
import csv

def save_csv(data, filename="output.csv"):
    if not data:
        print("No data to save")
        return
    fieldnames = list(data[0].keys())
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)
    print(f"Saved {len(data)} rows to {filename}")

save_csv(results)
```

---

## Markdown Table

```python
def save_markdown(data, filename="output.md"):
    if not data:
        return
    headers = list(data[0].keys())
    lines = []
    lines.append("| " + " | ".join(headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in data:
        values = [str(row.get(h, "")).replace("|", "\\|") for h in headers]
        lines.append("| " + " | ".join(values) + " |")
    with open(filename, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print(f"Saved {len(data)} rows to {filename}")

save_markdown(results)
```

---

## Webhook POST

```python
import requests
import time
import logging

log = logging.getLogger(__name__)

def post_to_webhook(data, webhook_url, batch_size=100, max_retries=3):
    """POST data to webhook in batches with retry."""
    batches = [data[i:i+batch_size] for i in range(0, len(data), batch_size)]
    for i, batch in enumerate(batches):
        for attempt in range(max_retries):
            try:
                resp = requests.post(
                    webhook_url,
                    json={"data": batch, "batch": i+1, "total_batches": len(batches)},
                    headers={"Content-Type": "application/json"},
                    timeout=30
                )
                resp.raise_for_status()
                log.info(f"Batch {i+1}/{len(batches)} sent ({len(batch)} records)")
                break
            except Exception as e:
                wait = 2 ** attempt
                log.warning(f"Webhook failed (attempt {attempt+1}): {e}. Retrying in {wait}s")
                time.sleep(wait)
                if attempt == max_retries - 1:
                    log.error(f"Batch {i+1} failed after {max_retries} attempts")

post_to_webhook(results, "https://your-webhook-url.com/endpoint")
```

---

## Save + Send (both)

```python
save_json(results, "output.json")
post_to_webhook(results, WEBHOOK_URL)
```

---

## Timestamped Output Filename

```python
from datetime import datetime
from urllib.parse import urlparse

def output_filename(url, ext="json"):
    domain = urlparse(url).netloc.replace("www.", "")
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    return f".scraping/output/{domain}-{ts}.{ext}"
```

---

## Scheduling (optional — ask user at end of session)

```python
# Generate a cron job entry for recurring scrapes
import subprocess

def add_cron(script_path, schedule="0 * * * *"):
    """Add cron job. Default: every hour."""
    job = f"{schedule} python {script_path}"
    subprocess.run(f'(crontab -l 2>/dev/null; echo "{job}") | crontab -', shell=True)
    print(f"Cron job added: {job}")

# Or generate a simple scheduler script:
scheduler_template = '''
import schedule
import time
import subprocess

def run_scraper():
    subprocess.run(["python", "scraper.py"])

schedule.every(1).hours.do(run_scraper)

while True:
    schedule.run_pending()
    time.sleep(60)
'''
```
