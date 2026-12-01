import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { spawnSync } from 'node:child_process';

const root = path.resolve(new URL('..', import.meta.url).pathname);
const validator = path.join(root, 'docs', 'reference', 'agents', 'label-readiness-validator.mjs');
const checkpoint = path.join(root, '.reports', 'checkpoints', 'label-readiness-validator-20261127.json');

function runValidator(item) {
  const tmp = path.join(root, 'tests', `.tmp-validator-item-${process.pid}-${Math.random().toString(36).slice(2)}.json`);
  fs.writeFileSync(tmp, JSON.stringify(item, null, 2));
  try {
    const result = spawnSync(process.execPath, [validator, tmp], { encoding: 'utf8' });
    return { status: result.status, output: JSON.parse(result.stdout || '{}') };
  } finally {
    fs.unlinkSync(tmp);
  }
}

const report = JSON.parse(fs.readFileSync(checkpoint, 'utf8'));

test('label-readiness validator accepts a ready ticket fixture', () => {
  const fixture = report.fixtures.find(f => f.id === 'ticket-ready');
  assert.ok(fixture, 'ticket-ready fixture exists');
  const { status, output } = runValidator(fixture);
  assert.equal(status, 0, `validator should exit 0 for valid fixture, got ${status}`);
  assert.equal(output.valid, true, 'ready ticket should be valid');
  assert.deepEqual(output.errors, [], 'ready ticket should have no errors');
});

test('label-readiness validator rejects missing risk and unresolved blocker', () => {
  const fixture = report.fixtures.find(f => f.id === 'ticket-missing-risk-and-blocked');
  assert.ok(fixture, 'ticket-missing-risk-and-blocked fixture exists');
  const { status, output } = runValidator(fixture);
  assert.equal(status, 1, `validator should exit 1 for invalid fixture, got ${status}`);
  assert.equal(output.valid, false, 'ticket with missing risk and unresolved blocker should be invalid');
  assert.deepEqual(output.errors, fixture.expected.errors, 'errors should match fixture expected');
});

test('label-readiness validator rejects subspec without native parent relation', () => {
  const fixture = report.fixtures.find(f => f.id === 'subspec-text-only-parent');
  assert.ok(fixture, 'subspec-text-only-parent fixture exists');
  const { status, output } = runValidator(fixture);
  assert.equal(status, 1, `validator should exit 1 for invalid fixture, got ${status}`);
  assert.equal(output.valid, false, 'subspec without native parent should be invalid');
  assert.deepEqual(output.errors, fixture.expected.errors, 'errors should match fixture expected');
});

test('validator emits a report even on failure', () => {
  const fixture = report.fixtures.find(f => f.id === 'ticket-missing-risk-and-blocked');
  const { output } = runValidator(fixture);
  assert.ok(output.id, 'report includes id');
  assert.ok(output.level, 'report includes level');
  assert.ok(Array.isArray(output.errors), 'report includes errors array');
  assert.ok(Array.isArray(output.warnings), 'report includes warnings array');
  assert.ok(Array.isArray(output.rules), 'report includes rules array');
});

function validTicket(overrides = {}) {
  return {
    id: 'extra-fixture',
    level: 'ticket',
    labels: ['type:maintenance', 'area:requirements', 'status:ready', 'priority:high', 'risk:medium'],
    body: { requirements: 'r', seam: 's', tests: 't', evidence: 'e', blockedBy: 'None' },
    parent: { level: 'sub-spec', status: 'ready', hierarchy: true },
    hierarchy: true,
    blockedBy: [],
    ...overrides,
  };
}

test('validator rejects unknown required label values', () => {
  const { output } = runValidator(validTicket({
    labels: ['type:maintenance', 'area:other', 'status:bogus', 'priority:invalid', 'risk:invalid'],
  }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('LABEL.AREA_UNKNOWN'));
  assert.ok(output.errors.includes('LABEL.STATUS_UNKNOWN'));
  assert.ok(output.errors.includes('LABEL.PRIORITY_UNKNOWN'));
  assert.ok(output.errors.includes('LABEL.RISK_UNKNOWN'));
});

test('validator rejects missing native hierarchy and blocked parent readiness', () => {
  const { output } = runValidator(validTicket({ hierarchy: false, parent: { status: 'blocked' } }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('HIERARCHY.NATIVE_RELATION_REQUIRED'));
  assert.ok(output.errors.includes('READINESS.PARENT_NOT_READY'));
});

test('validator requires explanations for blocked and needs-info statuses', () => {
  for (const status of ['blocked', 'needs-info']) {
    const { output } = runValidator(validTicket({
      labels: ['type:maintenance', 'area:requirements', `status:${status}`, 'priority:high', 'risk:medium'],
    }));
    assert.equal(output.valid, false);
    assert.ok(output.errors.includes('READINESS.EXPLANATION_REQUIRED'));
  }
});

test('validator preserves linked ticket labels for PRs', () => {
  const ticket = validTicket();
  const validPr = runValidator({
    ...ticket,
    id: 'pr-valid',
    level: 'pr',
    labels: ticket.labels.map(label => label.startsWith('status:') ? 'status:review' : label),
    linkedTicket: { labels: ticket.labels },
  });
  assert.equal(validPr.output.valid, true);

  const invalidPr = runValidator({
    ...ticket,
    id: 'pr-invalid',
    level: 'pr',
    labels: ticket.labels.slice(0, -1),
    linkedTicket: { labels: ticket.labels },
  });
  assert.equal(invalidPr.output.valid, false);
  assert.ok(invalidPr.output.errors.includes('PR.LABELS_MUST_PRESERVE_TICKET'));
});

test('validator enforces documented PR status transitions', () => {
  const labels = ['type:feature', 'area:requirements', 'status:review', 'priority:high', 'risk:medium'];
  const valid = runValidator({
    id: 'pr-transition',
    level: 'pr',
    labels,
    body: { blockedBy: 'None' },
    blockedBy: [],
    linkedTicket: { labels },
    transition: { event: 'opened', to: 'review' },
  });
  assert.equal(valid.output.valid, true);

  const invalid = runValidator({
    id: 'pr-transition-invalid',
    level: 'pr',
    labels: labels.map(label => label.replace('status:review', 'status:ready')),
    body: {},
    blockedBy: [],
    linkedTicket: { labels },
    transition: { event: 'opened', to: 'ready' },
  });
  assert.equal(invalid.output.valid, false);
  assert.ok(invalid.output.errors.includes('PR.STATUS_TRANSITION_INVALID'));
});

test('validator rejects closed status for an unmerged PR', () => {
  const labels = ['type:feature', 'area:requirements', 'status:blocked', 'priority:high', 'risk:medium'];
  const { output } = runValidator({
    id: 'pr-closed-unmerged',
    level: 'pr',
    labels,
    body: {},
    blockedBy: [],
    linkedTicket: { labels },
    transition: { event: 'closed-unmerged', to: 'closed' },
  });
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('PR.STATUS_TRANSITION_INVALID'));
});

test('validator accepts parent specs without a parent relation', () => {
  const { output } = runValidator({
    ...validTicket(),
    id: 'parent-spec',
    level: 'parent-spec',
    parent: {},
    labels: ['type:spec', 'area:requirements', 'status:ready', 'priority:high', 'risk:medium'],
  });
  assert.equal(output.valid, true);
});

test('validator enforces exact parent-spec and sub-spec type labels', () => {
  for (const [level, type] of [['parent-spec', 'maintenance'], ['sub-spec', 'maintenance']]) {
    const { output } = runValidator({
      ...validTicket(),
      id: `${level}-wrong-type`,
      level,
      parent: { hierarchy: level === 'sub-spec', status: 'ready' },
      labels: [`type:${type}`, 'area:requirements', 'status:ready', 'priority:high', 'risk:medium'],
    });
    assert.equal(output.valid, false);
    assert.ok(output.errors.includes('LABEL.TYPE_UNKNOWN'));
  }
});

test('validator accepts ticket-specific type labels', () => {
  const { output } = runValidator(validTicket({
    labels: ['type:feature', 'area:requirements', 'status:ready', 'priority:high', 'risk:medium'],
  }));
  assert.equal(output.valid, true);
});

test('validator rejects reserved types on tickets', () => {
  for (const type of ['spec', 'sub-spec', 'documentation']) {
    const { output } = runValidator(validTicket({
      labels: [`type:${type}`, 'area:requirements', 'status:ready', 'priority:high', 'risk:medium'],
    }));
    assert.equal(output.valid, false);
    assert.ok(output.errors.includes('LABEL.TYPE_UNKNOWN'));
  }
});

test('validator rejects missing and unknown levels', () => {
  for (const level of [undefined, 'unknown']) {
    const item = validTicket();
    if (level === undefined) delete item.level;
    else item.level = level;
    const { output } = runValidator(item);
    assert.equal(output.valid, false);
    assert.ok(output.errors.includes(level === undefined ? 'LEVEL.REQUIRED' : 'LEVEL.UNKNOWN'));
  }
});

test('validator reports malformed label entries instead of crashing', () => {
  const { output } = runValidator(validTicket({ labels: ['type:maintenance', null] }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('FIELD.LABELS_INVALID'));
});

test('validator does not apply issue readiness rules to PR snapshots', () => {
  const { output } = runValidator({
    id: 'pr-minimal',
    level: 'pr',
    labels: ['type:feature', 'area:requirements', 'status:review', 'priority:high', 'risk:medium'],
    body: {},
    blockedBy: [],
    linkedTicket: {
      labels: ['type:feature', 'area:requirements', 'status:review', 'priority:high', 'risk:medium'],
    },
  });
  assert.equal(output.valid, true);
});

test('validator rejects ready child under blocked parent states', () => {
  for (const parentStatus of ['blocked', 'needs-info']) {
    const { output } = runValidator(validTicket({
      parent: { status: parentStatus, hierarchy: true },
    }));
    assert.equal(output.valid, false, `parent ${parentStatus} must not allow ready child`);
    assert.ok(output.errors.includes('READINESS.PARENT_NOT_READY'));
  }
});

test('validator permits ready child after active or completed parent', () => {
  for (const parentStatus of ['in-progress', 'review', 'done']) {
    const { output } = runValidator(validTicket({
      parent: { level: 'sub-spec', status: parentStatus, hierarchy: true },
    }));
    assert.equal(output.valid, true, `parent ${parentStatus} is not below ready`);
  }
});

test('validator rejects whitespace-only readiness values', () => {
  const { output } = runValidator(validTicket({
    body: { requirements: '   ', seam: 's', tests: 't', evidence: 'e', blockedBy: 'None' },
  }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('READINESS.MISSING_SECTION'));
});

test('validator rejects placeholder readiness values', () => {
  const { output } = runValidator(validTicket({
    body: { requirements: 'TBD', seam: 's', tests: 't', evidence: 'e', blockedBy: 'None' },
  }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('READINESS.MISSING_SECTION'));
});

test('validator requires string readiness values', () => {
  const { output } = runValidator(validTicket({
    body: { requirements: {}, seam: 's', tests: 't', evidence: 'e', blockedBy: 'None' },
  }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('READINESS.MISSING_SECTION'));
});

test('validator uses top-level hierarchy evidence', () => {
  const item = validTicket({ hierarchy: false, parent: { status: 'ready', hierarchy: true } });
  const { output } = runValidator(item);
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('HIERARCHY.NATIVE_RELATION_REQUIRED'));
});

test('validator requires hierarchy parent levels', () => {
  const { output } = runValidator(validTicket({
    parent: { level: 'parent-spec', status: 'ready' },
  }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('HIERARCHY.PARENT_LEVEL_REQUIRED'));
});

test('validator reconciles native and body blockers', () => {
  const { output } = runValidator(validTicket({
    body: { requirements: 'r', seam: 's', tests: 't', evidence: 'e', blockedBy: '#25' },
    blockedBy: [],
  }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('READINESS.BLOCKER_METADATA_MISMATCH'));
});

test('validator rejects omitted native blockedBy', () => {
  const item = validTicket();
  delete item.blockedBy;
  const { output } = runValidator(item);
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('FIELD.BLOCKED_BY_REQUIRED'));
});

test('validator rejects invalid native blocker IDs and duplicates', () => {
  for (const blockedBy of [['25'], [null], [25, 25]]) {
    const { output } = runValidator(validTicket({ blockedBy }));
    assert.equal(output.valid, false);
    assert.ok(output.errors.includes('FIELD.BLOCKED_BY_INVALID'));
  }
});

test('validator reconciles blocker identities independent of order', () => {
  const { output } = runValidator(validTicket({
    blockedBy: [25, 26],
    body: { requirements: 'r', seam: 's', tests: 't', evidence: 'e', blockedBy: '#26 #25' },
  }));
  assert.equal(output.valid, false, 'ready item still fails because blockers are unresolved');
  assert.ok(!output.errors.includes('READINESS.BLOCKER_METADATA_MISMATCH'));
});

test('validator rejects unknown parent status', () => {
  const { output } = runValidator(validTicket({
    parent: { level: 'sub-spec', status: 'bogus', hierarchy: true },
  }));
  assert.equal(output.valid, false);
  assert.ok(output.errors.includes('READINESS.PARENT_NOT_READY'));
});

test('validator rejects malformed blocker text', () => {
  for (const blockedBy of ['garbage', 'None #25']) {
    const { output } = runValidator(validTicket({
      body: { requirements: 'r', seam: 's', tests: 't', evidence: 'e', blockedBy },
    }));
    assert.equal(output.valid, false);
    assert.ok(output.errors.includes('READINESS.BLOCKER_METADATA_MISMATCH'));
  }
});

test('validator permits incomplete pre-ready snapshots', () => {
  const { output } = runValidator({
    id: 'triage-ticket',
    level: 'ticket',
    labels: ['type:maintenance', 'area:requirements', 'status:triage', 'priority:high', 'risk:medium'],
    body: { blockedBy: 'None' },
    parent: { level: 'sub-spec', status: 'triage' },
    hierarchy: true,
    blockedBy: [],
  });
  assert.equal(output.valid, true);
});
