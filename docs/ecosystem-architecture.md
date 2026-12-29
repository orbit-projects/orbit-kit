# Orbit ecosystem ownership and integration map

This document maps the responsibilities of the independently released Orbit repositories. It
defines intended ownership and integration direction; it does not certify that every listed
contract is implemented or that every adapter has been tested against a live service. Each
repository README and API guide remains authoritative for its exact public surface and limits. The
shared policy is recorded in [ADR 0001](architecture/adr/0001-ecosystem-ownership-and-contract-policy.md).

## Architecture and dependency direction

Orbit applications compose the framework, optional capability packages, and selected provider
adapters:

```text
application
├── orbit-kit (optional default distribution)
│   ├── orbit-core (runtime and foundational contracts)
│   └── orbit-cli (operator presentation and command dispatch)
├── capability packages (domain APIs and provider-neutral contracts)
└── provider adapters (vendor SDKs, credentials, and transport)
```

The dependency direction is application → kit or Core → capability → provider adapter → vendor
SDK. A provider adapter may depend on the contract it implements. A capability must not depend on
one of its adapters, and a foundational contract must not depend on a higher-level orchestration
package. Optional test helpers belong in `orbit-testing`, not production runtime packages. The
workspace manifest scan found 115 direct runtime or optional Orbit dependency declarations and no
cycle among declared runtime edges on 2026-12-23. Dynamic imports and runtime interoperability need
their own review; this static result does not establish them.

## Repository responsibility map

| Repositories | Owns | Boundary and non-goals | Main integration seam |
|---|---|---|---|
| `orbit-core`, `orbit-kit`, `orbit-cli`, `orbit-testing`, `orbit-admin`, `orbit-devtools` | Core owns Python application composition, lifecycle, foundational models, ASGI, health, diagnostics, and UI-neutral plugin contracts. Kit selects a compatible default install. CLI owns terminal workflows and the `orbit` executable. Testing owns in-process application fixtures. Admin owns its separate dashboard and explicitly configured resources. Devtools owns optional local development helpers. | Core does not own vendor SDKs or the terminal UI. Kit does not copy runtime code or install providers. CLI does not invent plugin contracts or domain operations. Testing does not enter runtime dependencies. Admin is not Core's runtime or CLI. | Core's exported Python APIs, ASGI and plugin contracts; CLI's Typer commands and Rich/Textual presentation; Kit dependency metadata; Testing's public ASGI client and pytest fixtures. |
| `orbit-auth`, `orbit-auth-jwt`, `orbit-auth-oauth2`, `orbit-auth-rbac`, `orbit-security`, `orbit-secrets`, `orbit-secrets-aws`, `orbit-secrets-azure`, `orbit-secrets-gcp`, `orbit-secrets-ibm` | Auth owns provider-neutral principals, authentication, tokens, and authorization contracts. JWT and OAuth2 implement token and authorization flows. RBAC maps trusted roles to exact permissions. Security owns cross-cutting enforcement such as bounded rate limiting. Secrets owns secret references and async resolution; provider repositories own vendor access. | Authentication and identity do not become security policy. Security does not store secrets or reimplement identity. Secret adapters do not define application authorization. Provider SDKs stay out of contracts and Core. | Typed Core identity/security contracts; `orbit-auth` token and principal contracts; `orbit-secrets.SecretProvider`; adapters normalize vendor behavior and errors. |
| `orbit-config-server`, `orbit-config-server-http`, `orbit-discovery`, `orbit-discovery-go`, `orbit-cloud`, `orbit-cloud-aws`, `orbit-cloud-azure`, `orbit-cloud-gcp`, `orbit-cloud-ibm`, `orbit-gateway`, `orbit-graphql`, `orbit-kubernetes`, `orbit-kubernetes-go`, `orbit-argo`, `orbit-meshery` | Configuration server owns versioned remote snapshots; HTTP is its transport adapter. Discovery owns remote service-instance lookup; Go and Kubernetes packages provide implementations. Cloud owns provider-neutral inventory; cloud adapters own vendor queries. Gateway owns optional ASGI middleware. GraphQL owns its endpoint integration. Argo and Meshery own clients for those external APIs. | Remote discovery is distinct from Core's in-process registry. Cloud inventory is not general cloud resource management. Edge integrations do not replace Core routing or lifecycle. Argo and Meshery clients do not own Orbit application orchestration. | Typed capability protocols and explicit provider adapters; Core's config, identity, ASGI, lifecycle and telemetry contracts; documented protobuf or HTTP protocol where implementations cross language boundaries. |
| `orbit-data`, `orbit-sql`, `orbit-sql-mysql`, `orbit-sql-postgres`, `orbit-sql-sqlite`, `orbit-nosql`, `orbit-nosql-mongo`, `orbit-migrations`, `orbit-cache`, `orbit-cache-redis`, `orbit-vector`, `orbit-search`, `orbit-search-elasticsearch`, `orbit-search-opensearch`, `orbit-storage`, `orbit-storage-azure`, `orbit-storage-gcs`, `orbit-storage-s3`, `orbit-storage-ibm` | Data owns repositories and units of work. SQL, NoSQL, cache, vector, search, and object-storage packages own distinct capability APIs. Vendor packages implement only their corresponding capability. Migrations coordinates explicit SQL schema changes. | Core does not acquire database drivers. Capability APIs do not expose vendor-only types as shared contracts. Search, vector, and object storage remain separate responsibilities. Migrations does not choose a database for applications. | Capability-specific typed protocols and errors; adapters map provider results and lifecycle to those protocols. `orbit-saga-sql` also composes SQL and saga contracts. |
| `orbit-events`, `orbit-events-kafka`, `orbit-events-nats`, `orbit-events-rabbitmq`, `orbit-streams`, `orbit-streams-rust`, `orbit-workers`, `orbit-workers-rabbitmq`, `orbit-scheduler`, `orbit-saga`, `orbit-saga-sql`, `orbit-lock`, `orbit-resilience`, `orbit-email`, `orbit-notifications` | Events owns typed event contracts and delivery semantics. Streams owns bounded record processing. Workers own queued job execution; scheduler owns interval triggering. Saga coordinates distributed side effects and compensation. Lock owns leases. Resilience owns bounded retry, deadline, bulkhead, and circuit-breaker utilities. Email and notifications own destination-neutral messaging APIs. | These packages are not interchangeable workflow engines. Scheduler is not a durable queue. Saga is not AI workflow composition. Event transports do not own application jobs. Retry policy must not hide non-idempotent operations. | Core event, lifecycle, resilience, and telemetry contracts; event/work/lease protocols; transport adapters such as Kafka, NATS, RabbitMQ, and SQL persistence. |
| `orbit-logging`, `orbit-logging-opentelemetry`, `orbit-metrics`, `orbit-metrics-grafana`, `orbit-metrics-opentelemetry`, `orbit-metrics-prometheus`, `orbit-observability`, `orbit-tracing` | Logging, metrics, and tracing own distinct signals and provider-neutral APIs. OpenTelemetry packages adapt those APIs. Prometheus exposes metric snapshots. Grafana packages dashboards. Observability coordinates bounded flush and shutdown for selected providers. | The packages must not add a second Core telemetry runtime, duplicate signal storage, or leak secrets, prompts, tool arguments, or user payloads. A dashboard is not a metrics backend. | Core correlation context and immutable snapshots; injected OpenTelemetry exporters; Prometheus exposition; explicit lifecycle registration. |
| `orbit-realtime`, `orbit-realtime-go`, `orbit-realtime-rust`, `orbit-sockets`, `orbit-sockets-go`, `orbit-sockets-rust`, `orbit-webrtc`, `orbit-webrtc-go` | Realtime owns bounded server-sent events framing. Sockets own WebSocket sessions and standalone listeners. WebRTC owns peer and signaling behavior. Go and Rust repositories implement their language-specific counterparts where documented. | These packages do not add a second ASGI server or web framework. SSE, WebSocket, and WebRTC remain separate protocols. Cross-language similarity does not imply wire compatibility unless a shared protocol is documented. | Core ASGI contracts for Python integrations; standard `net/http`, `http-body`, or explicitly versioned wire contracts for other languages; bounded framing and lifecycle APIs. |
| `orbit-ai`, `orbit-ai-providers`, `orbit-ai-rag`, `orbit-ai-agents`, `orbit-ai-workflows`, `orbit-ai-mcp`, `orbit-ai-security`, `orbit-ai-evaluation`, `orbit-ai-observability`, `orbit-ai-serving` | AI owns model-neutral request and response contracts. Providers implement model backends. RAG currently defines document, chunk, embedding, retrieval, and reranking contracts; it has no end-to-end generation flow. Agents own agent and tool contracts. Workflows own multi-step AI composition. MCP owns protocol integration. Security, evaluation, observability, and serving own their named AI concerns. | AI workflows do not replace saga. Agents do not own provider SDK implementations. AI security does not replace Orbit identity or core security. Serving does not change the base Core runtime contract. | `orbit-ai` typed model/provider interfaces; explicit adapter packages; Core identity, security, lifecycle and telemetry contracts where integrated. Provider credentials remain in configured providers or secret integrations. |

The names above are the 91 local repositories in the workspace inventory at the baseline date.
Check each repository's README, manifest, and CI workflow before relying on its supported versions
or behavior: file presence and package names alone are not evidence of capability quality.

## Shared contract expectations

Independent implementations should follow the contract owned by the lowest layer that needs the
behavior:

- **Types and configuration:** use typed public models and validate untrusted values at the
  boundary. Adapters may add provider configuration but must not change shared meaning.
- **Errors:** expose finite, documented error categories with actionable context. Preserve causes
  for diagnostics while removing credentials and provider payloads from display text.
- **Lifecycle and cancellation:** document who creates and closes each resource. Async operations
  honor cancellation and finite timeouts; shutdown is bounded and idempotent where practical.
- **Security:** keep authentication, authorization, transport security, and secret storage in their
  owning layers. Require explicit composition; UI confirmation is not authorization.
- **Telemetry:** propagate shared correlation context where supported and redact sensitive data.
- **Conformance:** adapter tests use deterministic local fakes against public contracts. Cross-repo
  tests verify composition at published seams. Live provider tests remain opt-in and are not a
  substitute for default contract tests.

Core owns the UI-neutral plugin action and authorization contracts. `orbit-cli` renders those
actions and dispatches them only for explicitly composed plugins. Capability packages own their
domain operations; provider adapters own vendor requests, credentials, translation, and cleanup.

## Version and migration policy

Each repository is released independently. Consumers depend directly on the package whose public
contract they use; Kit's dependency ranges are only a convenience for its documented default
composition. Keep runtime, optional, and development dependencies distinct, and preserve provider
SDKs as optional integrations.

Before a `1.0` release, a minor release may change public behavior when the change is intentional,
documented, tested, and accompanied by an upgrade path. Patch releases should remain compatible
where practical. After `1.0`, breaking public contract changes require a major release and
migration guidance. Security fixes may need an exceptional change when retaining old behavior is
unsafe. Deprecations identify the replacement and removal release; maintainers should preserve a
warning period where safe. Package versions and any separately versioned plugin or wire-contract
versions are distinct and must not be conflated.

Every cross-repository change should update the owning API docs and changelog, then verify
compatible dependency ranges and the adapter or application composition path. Update this map when
responsibility or dependency direction changes. Record architecture, lifecycle, security, or
compatibility decisions in an ADR in the repository that owns the affected contract.

## Representative composition paths

- **Default application:** application → Orbit Kit → Core runtime and CLI; add `orbit-testing`
  only to the application's test environment.
- **SQL persistence:** application → `orbit-data` → `orbit-sql` → a selected SQL adapter such as
  `orbit-sql-postgres` or `orbit-sql-sqlite` → driver.
- **Secrets:** application → `orbit-secrets` → one provider adapter → vendor SDK and identity.
- **Events:** application → Core event contract and `orbit-events` → one transport adapter such as
  Kafka, NATS, or RabbitMQ.
- **AI:** application → `orbit-ai` and selected provider, agent, RAG, workflow, or evaluation
  packages; add security and telemetry through their explicit contracts.

Each path must be verified through the public interfaces of the participating repositories. This
map records intended ownership; it does not certify package-index availability, deployment
configuration, or live-provider behavior.
