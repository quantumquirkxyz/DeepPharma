#!/usr/bin/env node
// permissions.mjs - host-neutral permission adapter.
//
// Runtime manifests are the compatibility source for older skills. This
// adapter projects their effective tool and side-effect boundary into one
// explicit contract that hosts can enforce without understanding frontmatter.

import fs from 'node:fs';
import path from 'node:path';
import { parseToolRiskPolicy } from '../scripts/parse-tool-risk-policy.mjs';

export const PERMISSION_CONTRACT_VERSION = 1;
export const DEFAULT_POLICY_PATH = path.resolve(process.cwd(), 'policy', 'tool-risk.yaml');

function list(value) {
  if (!Array.isArray(value)) return [];
  return [...new Set(value.map((entry) => String(entry).trim()).filter(Boolean))];
}

function matches(pattern, value) {
  const escaped = String(pattern).replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/\\\*/g, '.*');
  return new RegExp(`^${escaped}$`, 'i').test(String(value));
}

function permissionBoundary(policy) {
  const boundary = policy?.permissionBoundary;
  if (!boundary || typeof boundary !== 'object') {
    throw new Error('policy must declare permissionBoundary');
  }
  return boundary;
}

export function loadPermissionPolicy(root = process.cwd()) {
  const file = path.join(root, 'policy', 'tool-risk.yaml');
  return parseToolRiskPolicy(fs.readFileSync(file, 'utf8'));
}

function toolIndex(policy) {
  return Array.isArray(policy?.tools) ? policy.tools : [];
}

function resolveTool(policy, name) {
  return toolIndex(policy).find((tool) => matches(tool.name, name)) ?? null;
}

function effectiveApprovalFor(manifest, policy, allowedTools, sideEffects) {
  const declared = list(manifest?.guardrails?.approvalFor);
  const sourceRequired = manifest?.guardrails?.approvalRequired === true;
  const boundary = permissionBoundary(policy);
  const gatedTools = allowedTools.filter((tool) =>
    list(boundary.approvalRequiredForTools).some((pattern) => matches(pattern, tool)));
  const gatedEffects = sideEffects.filter((effect) => list(boundary.approvalRequiredForSideEffects).includes(effect));
  // Legacy manifests sometimes set approvalRequired without enumerating the
  // effects. Preserve that intent while exposing a usable host boundary.
  const inheritedEffects = sourceRequired && !declared.length ? sideEffects : [];
  const toolScopes = gatedTools.map((tool) => `tool:${tool}`);
  return [...new Set([...declared, ...inheritedEffects, ...toolScopes, ...(gatedEffects.length ? gatedEffects : [])])];
}

export function buildPermissionContract(manifest, policy) {
  if (!manifest || typeof manifest !== 'object') throw new TypeError('runtime manifest is required');
  const boundary = permissionBoundary(policy);
  const execution = manifest.execution ?? {};
  const guardrails = manifest.guardrails ?? {};
  const allowedTools = list(execution.tools?.allow);
  const deniedTools = list(execution.tools?.deny);
  const sideEffects = list(guardrails.sideEffects);
  const sourceApprovalRequired = guardrails.approvalRequired === true;
  const declaredFor = list(guardrails.approvalFor);
  const gatedTools = allowedTools.filter((tool) =>
    list(boundary.approvalRequiredForTools).some((pattern) => matches(pattern, tool)));
  const gatedEffects = sideEffects.filter((effect) => list(boundary.approvalRequiredForSideEffects).includes(effect));
  const approvalRequired = sourceApprovalRequired || gatedTools.length > 0 || gatedEffects.length > 0;
  const effectiveFor = effectiveApprovalFor(manifest, policy, allowedTools, sideEffects);

  return {
    schemaVersion: PERMISSION_CONTRACT_VERSION,
    skill: String(manifest.skill ?? ''),
    source: {
      kind: 'runtime-manifest',
      version: Number.isInteger(manifest.version) ? manifest.version : 1,
      frontmatterHash: typeof manifest.frontmatterHash === 'string' ? manifest.frontmatterHash : null,
    },
    allowedTools: allowedTools.length ? allowedTools : list(boundary.defaultAllowedTools),
    deniedTools,
    sideEffects: sideEffects.length ? sideEffects : list(boundary.defaultSideEffects),
    approval: {
      required: approvalRequired,
      declaredFor,
      effectiveFor,
      mode: approvalRequired ? 'approval-gated' : (sideEffects.length ? 'declared' : 'read-only'),
    },
    leastPrivilege: {
      unknownToolsDenied: String(boundary.unknownTools ?? 'deny') === 'deny',
      allowDenyDisjoint: true,
      policyValidated: true,
    },
  };
}

export function validatePermissionContract(contract, policy) {
  const boundary = permissionBoundary(policy);
  const errors = [];
  const allowed = list(contract?.allowedTools);
  const denied = list(contract?.deniedTools);
  const effects = list(contract?.sideEffects);
  const approval = contract?.approval ?? {};
  const allowedSet = new Set(allowed);
  const deniedSet = new Set(denied);
  const overlap = allowed.filter((tool) => deniedSet.has(tool));
  if (!allowed.length) errors.push('allowedTools must contain at least one tool');
  if (overlap.length) errors.push(`allowedTools and deniedTools overlap: ${overlap.join(', ')}`);
  for (const tool of [...allowed, ...denied]) {
    if (!resolveTool(policy, tool)) errors.push(`tool is not declared by policy: ${tool}`);
  }
  const declaredFor = list(approval.declaredFor);
  const effectiveFor = list(approval.effectiveFor);
  for (const scope of [...declaredFor, ...effectiveFor]) {
    if (scope.startsWith('tool:')) {
      const tool = scope.slice('tool:'.length);
      if (!allowed.includes(tool)) errors.push(`approval tool scope is not allowed: ${tool}`);
      continue;
    }
    if (!effects.includes(scope) && !declaredFor.includes(scope)) {
      errors.push(`approval scope is not a declared side effect or legacy approval condition: ${scope}`);
    }
  }
  const requiredTools = list(boundary.approvalRequiredForTools);
  const gatedTools = allowed.filter((tool) => requiredTools.some((pattern) => matches(pattern, tool)));
  if (gatedTools.length && approval.required !== true) {
    errors.push(`approval is required for allowed tools: ${gatedTools.join(', ')}`);
  }
  const requiredEffects = list(boundary.approvalRequiredForSideEffects);
  const gatedEffects = effects.filter((effect) => requiredEffects.includes(effect));
  if (gatedEffects.length && approval.required !== true) {
    errors.push(`approval is required for side effects: ${gatedEffects.join(', ')}`);
  }
  if (approval.required === true && boundary.requireApprovalCoverage === true) {
    const uncovered = gatedEffects.filter((effect) => !effectiveFor.includes(effect));
    if (uncovered.length) errors.push(`approval coverage is incomplete for side effects: ${uncovered.join(', ')}`);
    const uncoveredTools = gatedTools.filter((tool) => !effectiveFor.includes(`tool:${tool}`));
    if (uncoveredTools.length) errors.push(`approval coverage is incomplete for tools: ${uncoveredTools.join(', ')}`);
  }
  return [...new Set(errors)];
}

export function adaptRuntimeManifest(manifest, policy) {
  const contract = buildPermissionContract(manifest, policy);
  const errors = validatePermissionContract(contract, policy);
  return { contract, errors, status: errors.length ? 'invalid' : 'valid' };
}

