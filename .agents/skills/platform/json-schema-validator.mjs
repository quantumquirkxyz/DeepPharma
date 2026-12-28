// Draft-07/2020-12 compatible validator for local JSON artifacts.
export function validateJson(schema, value, options = {}) {
  const errors = [];
  const root = options.rootSchema ?? schema;
  const equal = (a, b) => JSON.stringify(a) === JSON.stringify(b);
  const type = (v) => v === null ? 'null' : Array.isArray(v) ? 'array' : Number.isInteger(v) ? 'integer' : typeof v;
  const matches = (v, expected) => (Array.isArray(expected) ? expected : [expected]).some((t) => t === 'number' ? typeof v === 'number' && Number.isFinite(v) : type(v) === t);
  const pointer = (target, fragment) => fragment === '' ? target : fragment.slice(2).split('/').reduce((current, part) => current?.[part.replaceAll('~1', '/').replaceAll('~0', '~')], target);
  const resolve = (node, scope) => {
    if (!node?.$ref) return { schema: node, root: scope };
    if (node.$ref.startsWith('#/')) return { schema: pointer(scope, node.$ref), root: scope };
    if (typeof options.resolveRef !== 'function') return { error: `unresolved external reference: ${node.$ref}` };
    const resolved = options.resolveRef(node.$ref, scope);
    if (!resolved?.schema) return { error: `unresolved external reference: ${node.$ref}` };
    return { schema: pointer(resolved.schema, resolved.fragment ?? ''), root: resolved.schema };
  };
  const dateTime = (v) => typeof v === 'string' && /^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$/.test(v) && !Number.isNaN(Date.parse(v));
  const visit = (raw, instance, pointerPath, scope = root) => {
    const resolved = resolve(raw, scope);
    if (resolved.error) { errors.push(`${pointerPath}: ${resolved.error}`); return; }
    const s = resolved.schema;
    const nextScope = resolved.root;
    if (s === true || s == null) return;
    if (s === false) { errors.push(`${pointerPath}: schema is false`); return; }
    if (s.allOf) s.allOf.forEach((x) => visit(x, instance, pointerPath, nextScope));
    for (const keyword of ['anyOf', 'oneOf']) if (s[keyword]) {
      const results = s[keyword].map((x) => { const before = errors.length; visit(x, instance, pointerPath, nextScope); const ok = errors.length === before; errors.splice(before); return ok; });
      const count = results.filter(Boolean).length;
      if ((keyword === 'anyOf' && count === 0) || (keyword === 'oneOf' && count !== 1)) errors.push(`${pointerPath}: ${keyword} branch requirement failed`);
    }
    if (s.not) { const before = errors.length; visit(s.not, instance, pointerPath, nextScope); const matched = errors.length === before; errors.splice(before); if (matched) errors.push(`${pointerPath}: must not match not schema`); }
    if (s.if) { const before = errors.length; visit(s.if, instance, pointerPath, nextScope); const condition = errors.length === before; errors.splice(before); visit(condition ? s.then : s.else, instance, pointerPath, nextScope); }
    if (s.type && !matches(instance, s.type)) { errors.push(`${pointerPath}: expected ${JSON.stringify(s.type)}, got ${type(instance)}`); return; }
    if (s.const !== undefined && !equal(instance, s.const)) errors.push(`${pointerPath}: expected const`);
    if (s.enum && !s.enum.some((x) => equal(x, instance))) errors.push(`${pointerPath}: value is not in enum`);
    if (s.format === 'date-time' && !dateTime(instance)) errors.push(`${pointerPath}: invalid date-time`);
    if (typeof instance === 'string') { if (s.minLength !== undefined && instance.length < s.minLength) errors.push(`${pointerPath}: shorter than minLength`); if (s.maxLength !== undefined && instance.length > s.maxLength) errors.push(`${pointerPath}: longer than maxLength`); if (s.pattern && !new RegExp(s.pattern).test(instance)) errors.push(`${pointerPath}: does not match pattern`); }
    if (typeof instance === 'number') { if (s.minimum !== undefined && instance < s.minimum) errors.push(`${pointerPath}: below minimum ${s.minimum}`); if (s.maximum !== undefined && instance > s.maximum) errors.push(`${pointerPath}: above maximum ${s.maximum}`); if (s.exclusiveMinimum !== undefined && instance <= s.exclusiveMinimum) errors.push(`${pointerPath}: below exclusiveMinimum ${s.exclusiveMinimum}`); if (s.exclusiveMaximum !== undefined && instance >= s.exclusiveMaximum) errors.push(`${pointerPath}: above exclusiveMaximum ${s.exclusiveMaximum}`); }
    if (Array.isArray(instance)) { if (s.minItems !== undefined && instance.length < s.minItems) errors.push(`${pointerPath}: fewer than minItems`); if (s.maxItems !== undefined && instance.length > s.maxItems) errors.push(`${pointerPath}: more than maxItems`); if (s.uniqueItems && instance.some((x, i) => instance.slice(0, i).some((y) => equal(x, y)))) errors.push(`${pointerPath}: items are not unique`); if (s.items) instance.forEach((x, i) => visit(s.items, x, `${pointerPath}/${i}`, nextScope)); }
    if (instance && typeof instance === 'object' && !Array.isArray(instance)) { for (const key of s.required ?? []) if (!(key in instance)) errors.push(`${pointerPath}: missing required "${key}"`); const props = s.properties ?? {}; for (const [key, value] of Object.entries(instance)) { if (key in props) visit(props[key], value, `${pointerPath}/${key}`, nextScope); else if (s.additionalProperties === false) errors.push(`${pointerPath}: additional property "${key}" not allowed`); else if (s.additionalProperties && typeof s.additionalProperties === 'object') visit(s.additionalProperties, value, `${pointerPath}/${key}`, nextScope); } }
  };
  visit(schema, value, '$');
  return errors;
}
export function assertValid(schema, value, label = 'value') { const errors = validateJson(schema, value); if (errors.length) throw new Error(`${label} failed schema validation: ${errors.join('; ')}`); return value; }
