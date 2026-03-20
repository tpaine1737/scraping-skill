---
description: Scrape a website — just give me the URL and tell me what you need
argument-hint: <url>
---

# /scrape

Start an intelligent scraping session. Claude will guide you through a planning phase, analyze the target site, select the optimal scraping method, and generate a ready-to-run Python script.

## Workflow

**IMPORTANT: Use TodoWrite to create a todo for EACH step below before starting. Mark each todo complete as you finish it.**

### Step 1: Planning Phase

Ask questions **one at a time**. Show defaults in `[brackets]`. Accept an empty reply or "default"/"yes"/"ok" as confirmation of the default — apply it silently and move on. If the URL was provided as a command argument, skip Q1.

**Follow this branching tree exactly — do not ask skipped questions:**

**Q1** — "What is the target URL?" *(skip if provided as argument)*

**Q2** — "What data do you want to extract? List the fields (e.g. title, price, image URL)."

**Q3** — "Does the site require authentication? [default: No]"
- yes → **Q3a**: "Auth type: username+password / API key / cookie / OAuth token? [default: API key]"
- no → skip Q3a

**Q4** — "Scope: single page, paginated listing, or full site crawl? [default: single page]"
- paginated or crawl → **Q4a**: "Deduplicate — skip already-scraped URLs across sessions? [default: Yes]"
- single page → skip Q4a

**Q5** — "Output format: JSON / CSV / markdown / raw? [default: JSON]"

**Q6** — "Save to local file, POST to webhook, or both? [default: local file]"
- webhook or both → **Q6a**: "Webhook URL?"

**Q7** — "Do a dry run first (test on first page only)? [default: Yes]"

### Step 2: Reconnaissance

Invoke the **site-analyzer** agent with the target URL and extracted data description.

Wait for site-analyzer to complete. It will:
- Inspect network traffic, detect APIs, map DOM structure
- Convert found cURLs → Python → test live → confirm with user if API found
- Generate site profile and recommend a starting level

### Step 3: Decision Tree + Post-Recon Questions

Based on site-analyzer findings, evaluate the 6-factor decision tree (see `references/decision-tree.md`):
- Show the user which level was selected and why
- Confirm with user before proceeding

**Then ask conditional questions based on findings:**

**If Level 3+ is recommended:**
> "This site has strong anti-bot protection. Optimize for cost or performance?
> cost / balanced / performance [default: balanced]"

**If Level 4 is recommended:**
> "Level 4 requires proxies. Do you have a proxy list or rotating endpoint?"

### Step 4: Optional Phase 2 — URL Collection

Ask: "Do you want to collect all target URLs first before detailed scraping?"
- If yes: invoke **pagination-detective** agent, then generate URL collection script
- If no: proceed directly to script generation

### Step 5: Generate Script

Generate the Python scraping script for the chosen level, incorporating:
- Data-mapper extraction config (invoke **data-mapper** agent first)
- Auth layer if needed
- Pagination/crawl logic if needed
- Retry + backoff + logging
- User-configured rate limiting delay
- Output in user's chosen format

### Step 6: Script Review

Invoke **script-reviewer** agent. Show the full review report to the user.
User decides which issues to address.

### Step 7: Optional Dry Run

If user requested dry-run: run the script on first page only, show extracted sample.
Ask user to confirm before full run.

### Step 8: Execution

Save the script to `.scraping/output/<domain>-scraper.py`, then run it automatically via Bash. Stream output to the user in real time. Do not ask for permission — just run it.

### Step 9: Output Formatting

After extraction, invoke **output-formatter** agent:
- Schema confirmation → cleaning pipeline (if requested) → validation → 5-row preview → save/send

### Step 10: Scheduling (at end of session)

Ask: "Do you want to schedule recurring scrapes for this site? [default: No]"
- If yes: ask frequency + time, then generate cron job or scheduler script
- If no / empty reply: skip

---

## Quick Reference

| Issue encountered | Action |
|------------------|--------|
| 403 / bot detection | Invoke `anti-bot-advisor` |
| CAPTCHA | Invoke `captcha-resolver` |
| IP blocked | Invoke `proxy-manager` |
| Paginated results | Invoke `pagination-detective` |
| Need selectors | Invoke `data-mapper` |
| Proxy pool < 50% | `proxy-manager` alerts user |

---

## Example Usage

```
/scrape https://example.com/products
/scrape                                   (starts planning from Question 1)
```
