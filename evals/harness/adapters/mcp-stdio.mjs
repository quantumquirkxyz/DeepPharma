import { spawnProcess } from './stdio-runner.mjs';

export function createAdapter({ command, args = [], timeoutMs = 30000 } = {}) {
  if (!command) throw new Error('MCP command is required');
  return {
    name: 'mcp:stdio',
    async callTool({ name, arguments: input = {} }) {
      const request = JSON.stringify({ jsonrpc: '2.0', id: 1, method: 'tools/call', params: { name, arguments: input } });
      const { stdout, stderr, code } = await spawnProcess({
        command, args, timeoutMs, stdin: `${request}\n`,
      });
      if (code !== 0) throw new Error(`MCP process exited with ${code}`);
      try { return JSON.parse(stdout.trim()); } catch { throw new Error('MCP returned invalid JSON'); }
    },
  };
}

export default { createAdapter };
