import { spawnProcess } from './stdio-runner.mjs';

export function createAdapter({ command, args = [], timeoutMs = 120000 } = {}) {
  if (!command) throw new Error('agent command is required');
  return {
    name: 'agent:command',
    async run(request) {
      const { stdout, stderr, code } = await spawnProcess({
        command, args, cwd: request.cwd, timeoutMs,
        stdin: JSON.stringify(request),
      });
      if (code !== 0) throw new Error(`agent exited with ${code}: ${stderr.slice(-1000)}`);
      return { status: 'completed', output: stdout };
    },
  };
}

export default { createAdapter };
