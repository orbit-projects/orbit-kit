# Contributing to Orbit Kit

Orbit Kit owns the combined installation metadata and distribution documentation. Keep framework
runtime changes in `orbit-core` and interactive operator interface changes in `orbit-cli`; do not
copy their implementation into this repository.

## Before making a change

Read this guide and [the distribution architecture](docs/architecture.md). For behavior changes,
read the owning package's contribution guide and architecture docs. Check that the proposed change
belongs to the bundle rather than a dependency package.

## Local development

Follow the [development and release guide](docs/development.md) for the supported Python versions,
workspace setup, CI-equivalent checks, and package-index validation limits. Record package versions
and commands in the change description. Do not report external package-index or hosted CI evidence
unless it was actually run.

## Change expectations

- Keep the Core and CLI version ranges compatible and explain range changes in `CHANGELOG.md`.
- Keep provider-specific packages out of the default dependency set.
- Keep runtime API imports in their owning distributions.
- Add or update focused packaging tests when the default bundle changes.
- Update the architecture guide for changes to dependency ownership or release coordination.
- Follow the Apache-2.0 license and include the repository's license header in maintained source.

## Pull requests

Describe the installation behavior, package versions affected, and validation performed. Link a
related issue when available. Mention any package-index, release-order, or compatibility assumption
that could not be checked locally.
