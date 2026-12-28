// Canonical parser for SKILL.md frontmatter. Consumers normalize their
// domain-specific fields after this lossless scalar/list parse.
export function parseFrontmatter(text) {
  if (!String(text).startsWith('---')) return {};
  const end = text.indexOf('\n---', 3);
  if (end === -1) return {};
  const out = {};
  let active = null;
  for (const line of text.slice(4, end).split(/\r?\n/)) {
    const key = line.match(/^([A-Za-z][A-Za-z0-9_-]*):\s*(.*)$/);
    if (key) {
      active = key[1];
      const raw = key[2].replace(/^["']|["']$/g, '');
      if (raw === '') out[active] = [];
      else if (raw.startsWith('[') && raw.endsWith(']')) {
        try { out[active] = JSON.parse(raw); }
        catch { out[active] = raw.slice(1, -1).split(',').map((v) => v.trim()).filter(Boolean); }
      } else out[active] = raw;
      continue;
    }
    const item = line.match(/^\s+-\s+(.+)$/);
    if (item && active) {
      if (!Array.isArray(out[active])) out[active] = [];
      out[active].push(item[1].replace(/^["']|["']$/g, ''));
    }
  }
  return out;
}
