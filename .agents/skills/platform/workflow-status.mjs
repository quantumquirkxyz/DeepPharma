export const WORKFLOW_STATUSES = Object.freeze([
  'planned', 'leased', 'running', 'awaiting-approval', 'verifying',
  'succeeded', 'failed', 'blocked', 'cancelled', 'crashed', 'resumable',
  'outcome-unknown', 'validation-failed', 'budget-exceeded',
  'repeated-action', 'stale-input', 'superseded', 'audit-incomplete',
]);

const LEGACY_STATUS_ALIASES = Object.freeze({
  discovered: 'planned',
  authorized: 'planned',
  needs_approval: 'awaiting-approval',
  validating: 'verifying',
  review: 'verifying',
  completed: 'succeeded',
  retryable_failed: 'resumable',
});

export function normalizeWorkflowStatus(value, { strict = false } = {}) {
  if (typeof value !== 'string' || value.length === 0) {
    if (strict) throw new Error('workflow status is required');
    return 'audit-incomplete';
  }
  if (WORKFLOW_STATUSES.includes(value)) return value;
  if (LEGACY_STATUS_ALIASES[value]) return LEGACY_STATUS_ALIASES[value];
  if (strict) throw new Error(`unknown workflow status: ${value}`);
  return 'audit-incomplete';
}
