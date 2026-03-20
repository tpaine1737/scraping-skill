/**
 * Scraping Skill plugin for OpenCode.ai
 *
 * Injects scraping skill bootstrap context via system prompt transform.
 * Auto-registers skills directory via config hook (no symlinks needed).
 */

import path from 'path';
import fs from 'fs';
import os from 'os';
import { fileURLToPath } from 'url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

const extractAndStripFrontmatter = (content) => {
  const match = content.match(/^---\n([\s\S]*?)\n---\n([\s\S]*)$/);
  if (!match) return { frontmatter: {}, content };

  const frontmatterStr = match[1];
  const body = match[2];
  const frontmatter = {};

  for (const line of frontmatterStr.split('\n')) {
    const colonIdx = line.indexOf(':');
    if (colonIdx > 0) {
      const key = line.slice(0, colonIdx).trim();
      const value = line.slice(colonIdx + 1).trim().replace(/^["']|["']$/g, '');
      frontmatter[key] = value;
    }
  }

  return { frontmatter, content: body };
};

export const ScrapingSkillPlugin = async ({ client, directory }) => {
  const scrapingSkillsDir = path.resolve(__dirname, '../../skills');

  const getBootstrapContent = () => {
    const skillPath = path.join(scrapingSkillsDir, 'scraping', 'SKILL.md');
    if (!fs.existsSync(skillPath)) return null;

    const fullContent = fs.readFileSync(skillPath, 'utf8');
    const { content } = extractAndStripFrontmatter(fullContent);

    const toolMapping = `**Tool Mapping for OpenCode:**
When skills reference tools you don't have, substitute OpenCode equivalents:
- \`Skill\` tool → OpenCode's native \`skill\` tool
- \`Task\` tool with subagents → Use OpenCode's \`@mention\` syntax
- \`TodoWrite\` → \`todowrite\`
- \`Read\`, \`Write\`, \`Edit\`, \`Bash\` → Your native file/shell tools

**Agents available:** site-analyzer, script-reviewer, anti-bot-advisor, pagination-detective, data-mapper, proxy-manager, captcha-resolver, output-formatter`;

    return `<SCRAPING_SKILL_BOOTSTRAP>
You have the scraping skill loaded.

${content}

${toolMapping}
</SCRAPING_SKILL_BOOTSTRAP>`;
  };

  return {
    config: async (config) => {
      config.skills = config.skills || {};
      config.skills.paths = config.skills.paths || [];
      if (!config.skills.paths.includes(scrapingSkillsDir)) {
        config.skills.paths.push(scrapingSkillsDir);
      }
    },

    'experimental.chat.system.transform': async (_input, output) => {
      const bootstrap = getBootstrapContent();
      if (bootstrap) {
        (output.system ||= []).push(bootstrap);
      }
    }
  };
};
