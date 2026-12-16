# TIL: Distributed Tracing with Correlation IDs

*Date: 2026-12-15*

## Summary / Problem Statement

When a single user request flows through multiple microservices, debugging failures becomes a nightmare. Logs exist in five different systems, timestamps don't align perfectly, and there's no way to tell which log entries belong to the same original request. Distributed tracing with **Correlation IDs** solves this by threading a unique identifier through every hop in the call chain.

---

## Key Concepts & Technical Details

**What is a Correlation ID?**
- A unique identifier (typically a UUID v4) generated at the entry point of a request — usually an API gateway or the first service to receive it.
- Propagated downstream via HTTP headers (e.g., `X-Correlation-ID` or `X-Request-ID`) and included in every log statement.

**How it works end-to-end:**
1. Request arrives → generate `correlationId = uuid()` if none exists, otherwise forward the incoming one.
2. Attach it to the request context / thread-local storage.
3. Every log statement automatically includes the ID via a logging middleware or MDC (Mapped Diagnostic Context in Java/Logback).
4. When calling downstream services, inject the ID into outbound HTTP headers.
5. Aggregate logs across services by filtering on the shared ID.

**Tooling that builds on this:**
- **OpenTelemetry** standardizes trace/span propagation using `traceparent` headers (W3C Trace Context spec).
- **Jaeger / Zipkin** visualize full distributed traces built from these correlated spans.
- **ELK Stack / Datadog** let you query logs by `correlationId` across all services in one search.

---

## Practical Takeaway / Real-world Gotcha

> **Always accept and forward an existing Correlation ID — never blindly overwrite it.**

A common mistake is regenerating a new ID at each service boundary. This breaks the chain entirely. The correct pattern:

```
X-Correlation-ID: <use incoming value> ?? <generate new UUID>
```

- **Gotcha:** Async workers and message queues drop HTTP headers. You must explicitly embed the Correlation ID inside the **message payload** itself, then extract it on the consumer side before processing begins.
- Log the ID at **both entry and exit** of each service to make latency analysis straightforward.
