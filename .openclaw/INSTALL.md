# Installing Scraping Skill for OpenClaw

## Install from clawhub.com (when published)

```bash
openclaw plugins install scraping-skill
```

## Install from GitHub

```bash
openclaw plugins install github:batuhansedir/scraping-skill
```

## Install Locally

Point OpenClaw to your local clone in your config file (`~/.openclaw/config.json` or `openclaw.config.json`):

```json
{
  "plugins": {
    "load": {
      "paths": ["/path/to/scraping-skill"]
    },
    "entries": {
      "scraping-skill": {
        "enabled": true,
        "config": {
          "defaultDelay": 2,
          "defaultOutputFormat": "json",
          "profilesDir": ".scraping"
        }
      }
    }
  }
}
```

Restart OpenClaw to discover the skill.

## Verify

```bash
openclaw plugins list
openclaw plugins inspect scraping-skill
```

## Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `defaultDelay` | `2` | Seconds between requests |
| `defaultOutputFormat` | `"json"` | Output format (json/csv/markdown/raw) |
| `profilesDir` | `".scraping"` | Directory for site profiles and fingerprints |

## Model Selection

OpenClaw does not support per-skill model selection. The `model:` field in skill files is ignored. Set your model globally in your OpenClaw config:

```json
{
  "model": {
    "default": "claude-sonnet-4-6"
  }
}
```

## Usage

Once installed, describe any scraping task and the skill activates automatically:

> "Scrape all product listings from this e-commerce site and save as CSV"
> "Extract job postings from this company's careers page"

Or use the explicit command:

```
/scrape https://example.com/products
```

## Updating

```bash
openclaw plugins update scraping-skill
```

## Uninstalling

```bash
openclaw plugins uninstall scraping-skill
```
