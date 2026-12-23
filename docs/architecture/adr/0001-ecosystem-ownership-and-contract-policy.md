# ADR 0001: Orbit ecosystem ownership and contract policy

- Status: Accepted
- Date: 2026-12-23

## Context

Orbit is delivered as independently versioned repositories. Without a shared map, foundational
contracts, capabilities, provider adapters, and orchestration packages can acquire overlapping
responsibilities or incompatible integration assumptions. The workspace has 91 repositories and
more than 100 declared Orbit dependency edges, so package names alone do not provide enough
guidance for maintainers or application authors.

## Decision

Use the [ecosystem ownership and integration map](../../ecosystem-architecture.md) as the shared
statement of intended ownership, dependency direction, integration seams, and compatibility
expectations. Keep each public contract in its owning repository and make other repositories depend
on that public contract rather than private implementation details.

The dependency direction is application → Core or Kit → capability → provider adapter → vendor
SDK. Provider adapters implement capabilities without moving vendor dependencies into foundational
packages. Core retains framework runtime and UI-neutral plugin contracts; the CLI owns presentation
and command dispatch. Auth, security, and secrets remain distinct responsibilities. Event delivery,
stream processing, queued work, scheduling, and saga coordination remain distinct as well.

Each repository releases independently. Before `1.0`, a minor release may contain a breaking
public change when it is intentional, documented, tested, and has an upgrade path; patch releases
should remain compatible where practical. After `1.0`, breaking public changes require a major
release and migration guidance. Security fixes may require an exceptional change when the previous
behavior is unsafe. Package releases and any separately versioned extension or wire contracts have
separate version identifiers.

## Alternatives considered

- **Move every package into a monorepo:** rejected because repositories have separate maintainers,
  languages, release cadences, and provider dependencies.
- **Let each package define its own dependency and compatibility policy:** rejected because
  consumers need predictable integration between independently installed capabilities.
- **Make Core absorb shared capability APIs:** rejected because this would pull optional behavior
  and vendor constraints into the framework foundation.

## Consequences and migration

- New packages and cross-repository changes must follow the ownership map and update the owning
  repository's API docs and changelog.
- Existing documentation that conflicts with this policy needs review and an explicit migration
  decision; this ADR does not claim that every repository has already adopted identical wording.
- Provider adapters should use deterministic contract tests by default. Live provider checks stay
  opt-in and are not required for routine development.
- The published map describes intent. The current manifest scan is static evidence and must be
  supplemented by runtime contract tests and repository-specific CI results.
- Compatibility promises remain pre-release where a package says it is pre-1.0. This ADR does not
  promote any package to stable status.
