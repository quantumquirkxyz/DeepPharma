#!/usr/bin/env node
import fs from 'node:fs';
import { normalizeWorkflowStatus } from '../workflow-status.mjs';

const artifact = process.env.QUIRK_IMPLEMENT_ARTIFACT;
if (!artifact) process.exit(0);
if (!fs.existsSync(artifact)) {
  console.error(`[quirk-hook] required implementation artifact is missing: ${artifact}`);
  process.exit(1);
}
try {
  const parsed = JSON.parse(fs.readFileSync(artifact, 'utf8'));
  if (!parsed.operationId || typeof parsed.operationId !== 'string') throw new Error('operationId is required');
  const status = normalizeWorkflowStatus(parsed.status, { strict: true });
  if (!parsed.fixedPoint || typeof parsed.fixedPoint !== 'object') throw new Error('fixedPoint evidence is required');
  if (!Array.isArray(parsed.gates) || parsed.gates.length === 0) throw new Error('gate evidence is required');
  if (parsed.gates.some((gate) => !gate || gate.status !== 'pass' || typeof gate.name !== 'string')) {
    throw new Error('all gate evidence must have name and pass status');
  }
  if (status === 'succeeded' && parsed.fixedPoint.validated !== true) {
    throw new Error('succeeded artifacts require validated fixedPoint evidence');
  }
} catch (error) {
  console.error(`[quirk-hook] invalid implementation artifact: ${error.message}`);
  process.exit(1);
}
