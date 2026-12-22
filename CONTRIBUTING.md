# Contributing to Orbit Kit

Orbit Kit owns the combined installation metadata and distribution documentation. Keep framework
runtime changes in `orbit-core` and interactive operator interface changes in `orbit-cli`; do not
copy their implementation into this repository.

## Before making a change

Read this guide and [the distribution architecture](docs/architecture.md). For behavior changes,
read the owning package's contribution guide and architecture docs. Check that the proposed change
belongs to the bundle rather than a dependency package.

## Local development

Use Python 3.11 through 3.14. From the workspace root, install the sibling packages in editable
mode and install this project with its development tools:

```bash
python -m pip install -e ./orbit-core -e ./orbit-cli -e './orbit-testing[test]' -e './orbit-kit[dev]'
```

Run checks from the Orbit Kit directory:

```bash
python -m pytest
python -m ruff check src tests
python -m ruff format --check src tests scripts
python -m build
python scripts/check_package.py dist
pip-audit --skip-editable
```

When changing dependency metadata, validate the built wheel and source distribution and check the
resolved installation in a clean environment. Record package versions and commands in the change
description. Do not report external package-index or hosted CI evidence unless it was actually run.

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
