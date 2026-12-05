#!/usr/bin/env node
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { readToolRiskPolicy, defaultPolicyPath, PolicyParseError } from '../scripts/parse-tool-risk-policy.mjs';
import { verifyApproval } from '../approval-token.mjs';

const ASK_TIERS = new Set(['network', 'orchestration']);
function findTool(name, policy) {
  return policy.tools.find((tool) => tool.name === name)
    ?? policy.tools.find((tool) => tool.isPattern && tool.name.endsWith('*') && name.startsWith(tool.name.slice(0, -1)));
}
function emit(permissionDecision, permissionDecisionReason) {
  console.log(JSON.stringify({ hookSpecificOutput: { hookEventName: 'PreToolUse', permissionDecision, permissionDecisionReason } }));
}
async function readPayload() {
  let data = '';
  process.stdin.setEncoding('utf8');
  return new Promise((resolve) => {
    process.stdin.on('data', (chunk) => { data += chunk; });
    process.stdin.on('end', () => resolve(data));
    setTimeout(() => resolve(data), 2000).unref();
  });
}
async function main() {
  const args = process.argv.slice(2);
  const flag = args.indexOf('--tool');
  let payload = {};
  let toolName = flag >= 0 ? args[flag + 1] : null;
  if (!toolName) {
    try { payload = JSON.parse(await readPayload()) || {}; } catch { payload = {}; }
    toolName = payload.tool_name ?? payload.toolName;
  }
  if (!toolName) return emit('deny', 'missing tool_name in PreToolUse payload');
  let policy;
  try { ({ policy } = await readToolRiskPolicy(defaultPolicyPath(process.cwd()))); }
  catch (error) {
    const detail = error instanceof PolicyParseError ? error.message : String(error?.message ?? error);
    process.stderr.write(`[tool-risk-guard] policy unavailable (${detail}); guard denies action\n`);
    return emit('deny', 'tool risk policy unavailable; execution denied until a valid policy is installed');
  }
  const entry = findTool(toolName, policy);
  if (!entry) return emit('deny', `tool "${toolName}" is not declared in policy/tool-risk.yaml (defaultTier: deny)`);
  const needsApproval = entry.requiresApproval === true || entry.reversible === false || ASK_TIERS.has(entry.tier);
  if (needsApproval && payload.approval_token) {
    const secret = process.env.QUIRK_APPROVAL_SECRET;
    if (!secret) return emit('deny', 'approval token supplied but QUIRK_APPROVAL_SECRET is unavailable');
    const resource = typeof payload.resource === 'string' ? payload.resource : null;
    const verified = verifyApproval(payload.approval_token, { tool: toolName, resource }, secret);
    if (!verified.ok) return emit('deny', `approval token rejected: ${verified.reason}`);
    return emit('allow', `signed approval ${verified.approvalId} authorized this exact tool/resource request`);
  }
  if (entry.tier === 'read-only') return emit('allow', `tool "${toolName}" is read-only per policy/tool-risk.yaml`);
  if (needsApproval) return emit('ask', `tool "${toolName}" requires approval before each call`);
  return emit('allow', `tool "${toolName}" is reversible per policy/tool-risk.yaml`);
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  main().catch(() => emit('deny', 'tool-risk-guard crashed; execution denied')).then(() => process.exit(0));
}
