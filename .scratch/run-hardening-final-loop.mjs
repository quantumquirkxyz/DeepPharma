import { runLoop } from '../.agents/skills/platform/loop-runner.mjs';

const verdict = await runLoop({
  loopId: 'deepharma-final-verification-2026-12-15',
  budget: {
    stepLimit: 2,
    costLimit: 2,
    wallTimeLimitMs: 60000,
    maxConsecutiveFormatErrors: 1,
    repeatThreshold: 2,
    repeatWindow: 4,
    pingPongWindow: 4,
  },
  ledgerPath: '.scratch/loop-ledger-hardening-final.jsonl',
  steps: [
    { action: 'verify-product', args: { api: true, webUnit: true, docs: true }, result: { api: '162 passed', web: '2 passed', docs: '0 findings' } },
    { action: 'record-boundaries', args: { postgres: 'Kiri verified', playwright: 'environment blocked', concurrency: 'test pending' }, result: { status: 'recorded' } },
  ],
});
console.log(JSON.stringify(verdict, null, 2));
