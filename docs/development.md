# Development and release checks

Orbit Kit owns the combined installation metadata and bundle documentation. Core runtime changes
belong in `orbit-core`, terminal workflows in `orbit-cli`, and application test helpers in
`orbit-testing`. Review [the distribution architecture](architecture.md) before changing package
ownership or dependency ranges.

## Local setup

Orbit Kit supports CPython 3.11 through 3.14. From the workspace root, install the sibling
packages and Kit development dependencies:

```bash
python -m pip install --upgrade 'setuptools>=84.1.0,<85'
python -m pip install -e ./orbit-core -e ./orbit-cli -e './orbit-testing[test]' -e './orbit-kit[dev]'
```

From the `orbit-kit` directory, run the same quality and package checks used by CI:

```bash
python -m pytest -q
python -m ruff check src tests scripts
python -m ruff format --check src tests scripts
python -m build
python scripts/check_package.py dist
pip-audit --skip-editable --progress-spinner off
```

CI also installs the built wheel and source archive into separate targets and imports `orbit_kit`
from outside the checkout. The archive checks validate package metadata and ownership boundaries;
they do not prove that a published package index has the intended Core and CLI versions.

## Bundle changes

- Keep Core and CLI version ranges compatible and record range changes in `CHANGELOG.md`.
- Keep provider integrations outside the default dependency set. The `test` extra may install
  `orbit-testing`; it must not become a runtime dependency.
- Keep Core and CLI implementation modules in their owning distributions. Kit provides the
  combined installation experience rather than another runtime or command implementation.
- When changing dependencies, test both the default bundle and optional test extra. Use sibling
  editable installs for workspace development and distinguish that evidence from package-index
  resolution.
- Update the architecture guide when dependency ownership or release coordination changes.

## Release readiness

Before publishing, require the hosted CPython 3.11–3.14 matrix on the exact candidate commit. It
must pass packaging tests, Ruff, wheel and source builds, archive-content checks, isolated archive
imports, and the dependency audit. Review the dated changelog, supported Python range, license, and
Core/CLI dependency bounds. Resolve the intended published Core and CLI versions together with
Pydantic and server-host dependencies in a clean environment; editable workspace installs do not
validate package-index resolution. Report package-index and hosted CI evidence separately, and do
not imply that a local build was published.
