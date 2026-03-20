# Installing Scraping Skill for Codex

Enable scraping-skill in Codex via native skill discovery.

## Prerequisites

- Git

## Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com/batuhansedir/scraping-skill.git ~/.codex/scraping-skill
   ```

2. **Create the skills symlink:**
   ```bash
   mkdir -p ~/.agents/skills
   ln -s ~/.codex/scraping-skill/skills ~/.agents/skills/scraping-skill
   ```

   **Windows (PowerShell):**
   ```powershell
   New-Item -ItemType Directory -Force -Path "$env:USERPROFILE\.agents\skills"
   cmd /c mklink /J "$env:USERPROFILE\.agents\skills\scraping-skill" "$env:USERPROFILE\.codex\scraping-skill\skills"
   ```

3. **Restart Codex** to discover the skills.

## Verify

```bash
ls -la ~/.agents/skills/scraping-skill
```

You should see a symlink pointing to your scraping-skill skills directory.

## Updating

```bash
cd ~/.codex/scraping-skill && git pull
```

## Uninstalling

```bash
rm ~/.agents/skills/scraping-skill
rm -rf ~/.codex/scraping-skill
```

## Tool Mapping for Codex

When skill files reference Claude Code tools, use these equivalents:
- `Skill` tool → native skill discovery
- `Task` with subagents → agent spawn syntax
- `TodoWrite` → tasks
- `Read`, `Write`, `Edit`, `Bash` → native file/shell tools
