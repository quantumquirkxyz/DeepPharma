import { spawn } from 'node:child_process';

// Shared bounded stdio-process runner. Extracts the duplicated subprocess
// lifecycle (spawn, stdout/stderr accumulation, timeout/kill, error listener,
// close-code handling, stdin termination) that agent-command.mjs and
// mcp-stdio.mjs previously implemented independently. Each adapter keeps only
// its own request serialization and response parsing.
export function spawnProcess({ command, args = [], cwd, timeoutMs = 120000, stdin } = {}) {
  if (!command) throw new Error('command is required');
  return new Promise((resolve, reject) => {
    const child = spawn(command, args, { stdio: ['pipe', 'pipe', 'pipe'], cwd });
    let stdout = '';
    let stderr = '';
    const timer = setTimeout(() => { child.kill(); reject(new Error('process timed out')); }, timeoutMs);
    child.stdout.on('data', (chunk) => { stdout += chunk; });
    child.stderr.on('data', (chunk) => { stderr += chunk; });
    child.once('error', reject);
    child.once('close', (code) => {
      clearTimeout(timer);
      resolve({ stdout, stderr, code });
    });
    child.stdin.end(stdin);
  });
}

export default { spawnProcess };
