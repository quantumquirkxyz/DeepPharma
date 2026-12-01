#!/usr/bin/env node
/**
 * Label / readiness validator for issue #26.
 *
 * Reads a JSON item (issue / PR metadata) and emits a deterministic report:
 * { id, level, valid, errors, warnings, rules }.
 *
 * Errors are stable rule identifiers so reports can be compared without
 * parsing prose. The validator emits a report even on failure and never
 * claims readiness from partial evidence.
 *
 * Usage: label-readiness-validator.mjs <item-json-file>
 */
import fs from 'node:fs';

const REQUIRED_FAMILIES = {
  'parent-spec': ['type', 'status', 'priority', 'risk', 'area'],
  ticket: ['type', 'status', 'priority', 'risk', 'area'],
  'sub-spec': ['type', 'status', 'priority', 'risk', 'area'],
  spec: ['type', 'status', 'priority', 'risk', 'area'],
};

const ALLOWED_STATUS = [
  'triage', 'needs-info', 'ready', 'in-progress', 'review', 'done',
  'blocked', 'out-of-scope',
];
const ALLOWED_RISK = ['critical', 'high', 'medium', 'low', 'unknown'];
const ALLOWED_PRIORITY = ['critical', 'high', 'medium', 'low', 'unknown'];
const ALLOWED_TYPE = ['spec', 'sub-spec', 'maintenance', 'ticket', 'documentation'];

const READINESS_SECTIONS = ['requirements', 'seam', 'tests', 'evidence', 'blockedBy'];
const PLACEHOLDERS = new Set(['tbd', 'n/a', 'na', 'none', 'todo']);

function familyOf(label) {
  if (label.startsWith('area:')) return 'area';
  return label.split(':')[0];
}

function validate(item) {
  const errors = [];
  const warnings = [];
  const rules = [];
  const level = item.level;
  const rawLabels = item.labels;
  const labels = Array.isArray(rawLabels) ? rawLabels.filter(label => typeof label === 'string') : [];
  const body = item.body || {};
  const parent = item.parent || {};
  const blockedBy = item.blockedBy;
  if (!Array.isArray(blockedBy)) {
    errors.push('FIELD.BLOCKED_BY_REQUIRED');
    rules.push('FIELD.BLOCKED_BY_REQUIRED');
  }
  const nativeBlockedBy = Array.isArray(blockedBy) ? blockedBy : [];
  if (!Array.isArray(rawLabels) || rawLabels.some(label => typeof label !== 'string')) {
    errors.push('FIELD.LABELS_INVALID');
    rules.push('FIELD.LABELS_INVALID');
  }
  if (
    nativeBlockedBy.some(id => !Number.isInteger(id) || id <= 0) ||
    new Set(nativeBlockedBy).size !== nativeBlockedBy.length
  ) {
    errors.push('FIELD.BLOCKED_BY_INVALID');
    rules.push('FIELD.BLOCKED_BY_INVALID');
  }
  const statusLabel = labels.find(l => l.startsWith('status:'));
  const status = statusLabel ? statusLabel.split(':')[1] : null;

  // Group labels by family
  const byFamily = {};
  for (const label of labels) {
    const fam = familyOf(label);
    if (!byFamily[fam]) byFamily[fam] = [];
    byFamily[fam].push(label);
  }

  // --- Label rules ---
  if (!['parent-spec', 'sub-spec', 'ticket', 'pr'].includes(level)) {
    errors.push(level === undefined ? 'LEVEL.REQUIRED' : 'LEVEL.UNKNOWN');
    rules.push(level === undefined ? 'LEVEL.REQUIRED' : 'LEVEL.UNKNOWN');
  }
  const requiredFamilies = REQUIRED_FAMILIES[level] || REQUIRED_FAMILIES.ticket;
  for (const fam of requiredFamilies) {
    const famLabels = byFamily[fam] || [];
    if (famLabels.length === 0) {
      errors.push(`LABEL.${fam.toUpperCase()}_REQUIRED`);
      rules.push(`LABEL.${fam.toUpperCase()}_REQUIRED`);
    } else if (famLabels.length > 1) {
      errors.push('LABEL.DUPLICATE_IN_FAMILY');
      rules.push('LABEL.DUPLICATE_IN_FAMILY');
    } else {
      rules.push(`LABEL.${fam.toUpperCase()}_PRESENT`);
    }
  }

  const allowedValues = {
    type: level === 'parent-spec' ? ['spec'] :
      level === 'sub-spec' ? ['sub-spec'] :
      level === 'ticket' || level === 'pr' ? ['maintenance', 'feature', 'bug', 'architecture'] :
      ALLOWED_TYPE,
    status: ALLOWED_STATUS,
    priority: ALLOWED_PRIORITY,
    risk: ALLOWED_RISK,
    area: ['requirements'],
  };
  for (const [family, values] of Object.entries(allowedValues)) {
    for (const label of byFamily[family] || []) {
      const value = label.slice(family.length + 1);
      if (!values.includes(value)) {
        errors.push(`LABEL.${family.toUpperCase()}_UNKNOWN`);
        rules.push(`LABEL.${family.toUpperCase()}_UNKNOWN`);
      }
    }
  }

  // type:spec / type:sub-spec may not also use type:documentation
  const typeLabels = byFamily.type || [];
  if (
    typeLabels.some(l => l === 'type:spec' || l === 'type:sub-spec') &&
    typeLabels.includes('type:documentation')
  ) {
    errors.push('LABEL.TYPE_AND_DOCUMENTATION');
    rules.push('LABEL.TYPE_AND_DOCUMENTATION');
  }

  // --- Hierarchy rules ---
  if (level !== 'parent-spec' && level !== 'pr' && item.hierarchy !== true) {
    errors.push('HIERARCHY.NATIVE_RELATION_REQUIRED');
    rules.push('HIERARCHY.NATIVE_RELATION_REQUIRED');
  } else {
    rules.push('HIERARCHY.NATIVE_RELATION_OK');
  }
  const expectedParentLevel = level === 'sub-spec' ? 'parent-spec' :
    level === 'ticket' ? 'sub-spec' : null;
  if (expectedParentLevel && parent.level !== expectedParentLevel) {
    errors.push('HIERARCHY.PARENT_LEVEL_REQUIRED');
    rules.push('HIERARCHY.PARENT_LEVEL_REQUIRED');
  }

  if (level === 'pr') {
    const linkedLabels = item.linkedTicket?.labels;
    if (!Array.isArray(linkedLabels)) {
      errors.push('PR.LINKED_TICKET_REQUIRED');
      rules.push('PR.LINKED_TICKET_REQUIRED');
    } else if (linkedLabels
      .filter(label => !label.startsWith('status:'))
      .some(label => !labels.includes(label))) {
      errors.push('PR.LABELS_MUST_PRESERVE_TICKET');
      rules.push('PR.LABELS_MUST_PRESERVE_TICKET');
    } else {
      rules.push('PR.LABELS_PRESERVED');
    }
    if (item.transition) {
      const { event, to } = item.transition;
      const allowed = {
        opened: ['review'],
        'changes-requested': ['review'],
        merged: ['done'],
        'closed-unmerged': ['in-progress', 'blocked'],
      };
      if (!allowed[event]?.includes(to)) {
        errors.push('PR.STATUS_TRANSITION_INVALID');
        rules.push('PR.STATUS_TRANSITION_INVALID');
      } else if (to !== status) {
        errors.push('PR.STATUS_TRANSITION_MISMATCH');
        rules.push('PR.STATUS_TRANSITION_MISMATCH');
      } else {
        rules.push('PR.STATUS_TRANSITION_VALID');
      }
    }
    const valid = errors.length === 0;
    return { id: item.id, level, valid, errors, warnings, rules };
  }

  // --- Readiness rules ---
  if (status === 'ready') {
    for (const section of READINESS_SECTIONS) {
      const value = body[section];
      if (
        typeof value !== 'string' ||
        value.trim() === '' ||
        (section !== 'blockedBy' && PLACEHOLDERS.has(value.trim().toLowerCase()))
      ) {
        errors.push('READINESS.MISSING_SECTION');
        rules.push('READINESS.MISSING_SECTION');
        break;
      }
    }
  }
  rules.push('READINESS.SECTIONS_CHECKED');

  if (
    level !== 'parent-spec' &&
    status === 'ready' &&
    (
      ['triage', 'needs-info', 'blocked', 'out-of-scope', undefined].includes(parent.status) ||
      !ALLOWED_STATUS.includes(parent.status)
    )
  ) {
    errors.push('READINESS.PARENT_NOT_READY');
    rules.push('READINESS.PARENT_NOT_READY');
  }

  if (
    nativeBlockedBy.length > 0 &&
    status !== 'blocked' &&
    status !== 'needs-info'
  ) {
    errors.push('READINESS.BLOCKER_UNRESOLVED');
    rules.push('READINESS.BLOCKER_UNRESOLVED');
  }
  const bodyBlockedBy = body.blockedBy;
  const bodyText = typeof bodyBlockedBy === 'string' ? bodyBlockedBy.trim() : '';
  const bodyBlockers = bodyText === 'None'
    ? []
    : /^(?:#?[1-9]\d*)(?:\s+#?[1-9]\d*)*$/.test(bodyText)
      ? bodyText.split(/\s+/).map(value => Number(value.replace(/^#/, '')))
      : [NaN];
  if (
    bodyBlockers.length !== nativeBlockedBy.length ||
    bodyBlockers.some(id => !nativeBlockedBy.includes(id)) ||
    new Set(bodyBlockers).size !== bodyBlockers.length
  ) {
    errors.push('READINESS.BLOCKER_METADATA_MISMATCH');
    rules.push('READINESS.BLOCKER_METADATA_MISMATCH');
  }

  if (
    (status === 'blocked' || status === 'needs-info') &&
    (typeof body.explanation !== 'string' || body.explanation.trim() === '')
  ) {
    errors.push('READINESS.EXPLANATION_REQUIRED');
    rules.push('READINESS.BLOCKED_NEEDS_EXPLANATION');
  }

  const valid = errors.length === 0;
  return { id: item.id, level, valid, errors, warnings, rules };
}

// --- CLI ---
const args = process.argv.slice(2);
if (args.length === 0) {
  console.error('Usage: label-readiness-validator.mjs <item-json-file>');
  process.exit(2);
}

let item;
try {
  item = JSON.parse(fs.readFileSync(args[0], 'utf8'));
} catch (err) {
  console.error(`Invalid JSON input: ${err.message}`);
  process.exit(2);
}

const report = validate(item);
console.log(JSON.stringify(report, null, 2));
process.exit(report.valid ? 0 : 1);
