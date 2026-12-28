# Agents observability

**Status:** Phase 4 Ticket #153
**Scope:** Correlated request logging and tracing across `apps/agents` and
`apps/api`

`apps/agents` consumes the existing `X-Trace-Id` and `X-Correlation-Id`
headers. Its middleware preserves incoming values or generates both when a
request starts without them, places them in request context, returns them on
the response, and emits structured request events with both values.

OpenTelemetry spans are created for the agents request and for each
`packages/py-core` outbound API request. They use the active OpenTelemetry
context as one trace and attach the existing DeepPharma IDs as span
attributes; they do not replace the established headers with a second
identifier convention. The API middleware records the same incoming IDs in
its structured request events and returns them unchanged.

The integration test performs an `apps/agents` request whose handler calls the
real `apps/api` FastAPI application through the #152 client. It proves that
the API log event, agents response headers, span attributes, and OpenTelemetry
span trace all refer to the same request context.
