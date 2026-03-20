# Installing Scraping Skill for OpenCode

## Prerequisites

- [OpenCode](https://opencode.ai) installed

## Installation

Add scraping-skill to the `plugin` array in your `opencode.json` (global or project-level):

```json
{
  "plugin": ["scraping-skill@git+https://github.com/batuhansedir/scraping-skill.git"]
}
```

Restart OpenCode. The plugin auto-installs and registers all skills and agents.

Verify by asking: "Tell me about your scraping skill"

## Usage

Use OpenCode's native `skill` tool:

```
use skill tool to list skills
use skill tool to load scraping-skill/scraping
```

Or trigger passively by describing a scraping task.

## Updating

Skills update automatically on restart. To pin a version:

```json
{
  "plugin": ["scraping-skill@git+https://github.com/batuhansedir/scraping-skill.git#v1.0.0"]
}
```

## Model Selection

The `model:` field in agent files is Claude Code-specific and is ignored by OpenCode. Set your model globally in `opencode.json`:

```json
{
  "model": "anthropic/claude-sonnet-4-6",
  "plugin": ["scraping-skill@git+https://github.com/batuhansedir/scraping-skill.git"]
}
```

For cost-conscious usage, you can use a faster model — the skill works well with any capable model.

## Tool Mapping

When skills reference Claude Code tools, OpenCode equivalents are:
- `Skill` tool → OpenCode's native `skill` tool
- `Task` with subagents → `@mention` syntax
- `TodoWrite` → `todowrite`
- File operations → native tools

## Troubleshooting

### Plugin not loading
```bash
opencode run --print-logs "hello" 2>&1 | grep -i scraping
```

### Skills not found
Use `skill` tool to list discovered skills and verify the plugin is loading.
