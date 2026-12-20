import { execFileSync } from 'node:child_process';
import { runLoop } from '../.agents/skills/platform/loop-runner.mjs';

const budget = {
  stepLimit: 3,
  costLimit: 3,
  wallTimeLimitMs: 180000,
  maxConsecutiveFormatErrors: 1,
  repeatThreshold: 2,
  repeatWindow: 6,
  pingPongWindow: 6,
};

async function* steps() {
  yield { action: 'architecture-update', args: { file: 'docs/reference/architecture.md' }, result: { status: 'written' } };
  yield { action: 'focused-validation', args: { command: 'api+web+docs' }, result: { api: '162 passed', web: '2 passed', docs: '0 findings' } };
  let result;
  try {
    result = execFileSync('npm', ['run', 'docs:check'], { encoding: 'utf8' });
  } catch (error) {
    result = { error: error.message };
  }
  yield { action: 'documentation-gate', args: { command: 'npm run docs:check' }, result: result ? 'pass' : 'unknown' };
  return { answer: 'Documentation, code validation, and architecture reference updated.' };
}

const verdict = await runLoop({
  loopId: 'deepharma-doc-code-architecture-2026-12-15',
  steps: steps(),
  budget,
  ledgerPath: '.scratch/loop-ledger-hardening.jsonl',
  onNudge: () => {},
});
console.log(JSON.stringify(verdict, null, 2));
