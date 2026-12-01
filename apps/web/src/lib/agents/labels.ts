const AGENT_LABELS = {
  claude_code: "Claude Code",
  codex: "Codex",
  cursor: "Cursor",
  pi: "Pi",
  copilot: "Copilot",
} satisfies Record<string, string>;

export const AGENT_OPTIONS = Object.entries(AGENT_LABELS).map(([value, label]) => ({
  value,
  label,
}));

export function labelAgent(agent: string): string {
  return new Map<string, string>(Object.entries(AGENT_LABELS)).get(agent) ?? agent;
}
