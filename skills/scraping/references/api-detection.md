# API Detection Guide

Before building a scraper, always check if the site exposes a clean API. APIs return structured JSON directly — faster, cleaner, and more stable than HTML parsing.

---

## Step 1: Open DevTools Network Tab

1. Open the target URL in Chrome/Firefox
2. Open DevTools (F12) → **Network** tab
3. Filter by **Fetch/XHR**
4. Scroll the page, click things, trigger the data to load
5. Look for requests returning JSON

**Signs you found a good API:**
- Response `Content-Type: application/json`
- Response body is structured JSON with your target data fields
- URL contains `/api/`, `/graphql`, `/v1/`, `/v2/`, or ends in `.json`

---

## Step 2: Identify Full-Data Responses

Prioritize requests where:
- The JSON contains **all the fields** you want (not partial/summary data)
- The response is paginated cleanly (cursor, offset, or page param)
- Auth is simple (token in header, not complex OAuth)

Deprioritize:
- Responses that only have IDs (need separate detail calls)
- Responses behind complex auth flows
- GraphQL if you're not familiar with it

---

## Step 3: Copy as cURL

In Chrome DevTools → right-click the request → **Copy → Copy as cURL**

Example output:
```bash
curl 'https://api.example.com/products?page=1&limit=20' \
  -H 'Accept: application/json' \
  -H 'Authorization: Bearer eyJhbGc...' \
  -H 'User-Agent: Mozilla/5.0...'
```

---

## Step 4: Convert cURL to Python

The `site-analyzer` agent does this automatically. Manual conversion:

```python
import requests

# From the cURL above:
url = "https://api.example.com/products"
params = {"page": 1, "limit": 20}
headers = {
    "Accept": "application/json",
    "Authorization": "Bearer eyJhbGc...",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
}

resp = requests.get(url, params=params, headers=headers)
data = resp.json()
print(data)
```

**Test it immediately.** If it returns the expected JSON → use this approach, skip all escalation levels.

---

## Step 5: Detect GraphQL

Look for requests to `/graphql` or `/api/graphql`. These accept POST with a query body:

```python
import requests

url = "https://example.com/graphql"
headers = {"Content-Type": "application/json", "Authorization": "Bearer ..."}

# Introspection query to discover schema
query = {"query": "{ __schema { types { name } } }"}
resp = requests.post(url, json=query, headers=headers)
print(resp.json())

# Your actual data query
query = {
    "query": """
    {
      products(first: 20) {
        edges {
          node {
            id
            name
            price
          }
        }
      }
    }
    """
}
resp = requests.post(url, json=query, headers=headers)
items = resp.json()["data"]["products"]["edges"]
```

---

## Step 6: Detect Paginated APIs

| Pattern | URL example | Python |
|---------|------------|--------|
| Page number | `?page=2` | `params["page"] += 1` until empty array |
| Offset | `?offset=20&limit=20` | `params["offset"] += limit` until empty |
| Cursor | `?cursor=eyJ...` | use `next_cursor` from response |
| Has-more flag | `"has_more": true` | loop while `data["has_more"]` |

---

## Full API Scraping Template

```python
import requests
import json
import logging
import time
import random

log = logging.getLogger(__name__)

BASE_URL = "https://api.example.com/products"
HEADERS = {
    "Accept": "application/json",
    "Authorization": "Bearer YOUR_TOKEN",
}
DELAY_MIN = 0.5
DELAY_MAX = 1.5
OUTPUT_FILE = "products.json"

def fetch_page(page=1, limit=20):
    params = {"page": page, "limit": limit}
    log.info(f"Fetching page {page}")
    resp = requests.get(BASE_URL, params=params, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    return resp.json()

def scrape_all():
    all_items = []
    page = 1
    while True:
        data = fetch_page(page)
        items = data.get("items", data.get("data", data.get("results", [])))
        if not items:
            log.info(f"No more items at page {page}")
            break
        all_items.extend(items)
        log.info(f"Page {page}: {len(items)} items (total: {len(all_items)})")
        page += 1
        time.sleep(random.uniform(DELAY_MIN, DELAY_MAX))
    return all_items

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
    results = scrape_all()
    with open(OUTPUT_FILE, "w") as f:
        json.dump(results, f, indent=2)
    log.info(f"Saved {len(results)} items to {OUTPUT_FILE}")
```
