import { validateModelResponse } from '../adapter-contract.mjs';

const DEFAULT_TIMEOUT_MS = 120000;

function required(value, name) {
  if (typeof value !== 'string' || !value.trim()) throw new Error(`${name} is required`);
  return value;
}

// Provider-specific serialization/parsing isolated behind one strategy per
// protocol. Replaces the repeated `protocol === 'anthropic'` conditional that
// appeared across request building, message extraction, text extraction, and
// tool-call extraction.
const PROTOCOLS = {
  anthropic: {
    buildBody(request) {
      return {
        model: request.model,
        system: request.system,
        messages: request.messages,
        tools: request.tools,
        max_tokens: request.maxTokens,
        temperature: request.temperature,
      };
    },
    messages(payload) {
      return payload.content ?? [];
    },
    text(messages) {
      return messages.filter((item) => item.type === 'text').map((item) => item.text ?? '').join('\n');
    },
    calls(messages) {
      return messages.filter((item) => item.type === 'tool_use').map((item) => ({
        id: item.id ?? null,
        name: item.name,
        input: item.input ?? {},
      }));
    },
    stopReason(payload) {
      return payload.stop_reason ?? null;
    },
    model(payload, request) {
      return payload.model ?? request.model;
    },
  },
  'openai-compatible': {
    buildBody(request) {
      return {
        model: request.model,
        messages: [{ role: 'system', content: request.system }, ...request.messages],
        tools: (request.tools ?? []).map((tool) => ({
          type: 'function',
          function: { name: tool.name, description: tool.description, parameters: tool.input_schema },
        })),
        max_tokens: request.maxTokens,
        temperature: request.temperature,
      };
    },
    messages(payload) {
      return [payload.choices?.[0]?.message ?? {}];
    },
    text(messages) {
      return messages[0]?.content ?? '';
    },
    calls(messages) {
      return (messages[0]?.tool_calls ?? []).map((item) => ({
        id: item.id ?? null,
        name: item.function?.name,
        input: JSON.parse(item.function?.arguments ?? '{}'),
      }));
    },
    stopReason(payload) {
      return payload.choices?.[0]?.finish_reason ?? null;
    },
    model(payload, request) {
      return payload.model ?? request.model;
    },
  },
};

function strategyFor(protocol) {
  const strategy = PROTOCOLS[protocol];
  if (!strategy) throw new Error(`unsupported protocol: ${protocol}`);
  return strategy;
}

export function createAdapter(config = {}) {
  const endpoint = required(config.endpoint ?? process.env.QUIRK_MODEL_ENDPOINT, 'model endpoint');
  const apiKeyEnv = config.apiKeyEnv ?? 'QUIRK_MODEL_API_KEY';
  const timeoutMs = Math.max(1000, Number(config.timeoutMs ?? DEFAULT_TIMEOUT_MS));
  const protocol = config.protocol ?? 'openai-compatible';
  const strategy = strategyFor(protocol);

  return {
    name: `http:${protocol}`,
    async complete(request) {
      const key = process.env[apiKeyEnv];
      if (!key) throw new Error(`${apiKeyEnv} is not set; configure the adapter key externally`);
      const controller = new AbortController();
      const timer = setTimeout(() => controller.abort(), timeoutMs);
      try {
        const body = strategy.buildBody(request);
        const response = await fetch(endpoint, {
          method: 'POST',
          signal: controller.signal,
          headers: { 'content-type': 'application/json', authorization: `Bearer ${key}` },
          body: JSON.stringify(body),
        });
        if (!response.ok) throw new Error(`model endpoint returned HTTP ${response.status}`);
        const payload = await response.json();
        const message = strategy.messages(payload);
        const text = strategy.text(message);
        const calls = strategy.calls(message);
        return validateModelResponse({
          text,
          toolCalls: calls,
          usage: payload.usage ?? null,
          stopReason: strategy.stopReason(payload),
          responseModel: strategy.model(payload, request),
        });
      } finally { clearTimeout(timer); }
    },
  };
}

export default { createAdapter };
