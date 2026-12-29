# Changelog

All notable changes to Orbit Kit are documented here.

## [0.1.0a1] - Unreleased

### Added

- Remove sibling-checkout setup commands from public installation and development guides.
- Install the built wheel and source distribution into isolated targets and import the installed
  package in CI.
- Add a cross-repository ownership map, dependency direction, integration seams, compatibility
  guidance, and representative composition paths.
- Added `orbit-kit` as a combined installation of `orbit-core`, the `orbit-projects-cli`
  distribution (source repository `orbit-cli`), Pydantic, Uvicorn,
  Gunicorn, and `uvicorn-worker`.
- Added an optional `test` extra for application-level pytest fixtures from `orbit-testing`.
- Documented package ownership, dependency compatibility, local development, and release checks.
- Documented the supported Python 3.11–3.14 range.

### Fixed

- Omit the POSIX-only Gunicorn host dependencies from native Windows installations.

### Clarified

- Orbit AI RAG currently provides document, chunk, embedding, retrieval, and reranking contracts;
  its end-to-end generation flow is not implemented.
- Orbit Core remains the framework implementation and owner of the `orbit` Python namespace.
  Orbit Kit coordinates installation and does not replace or duplicate Core.

### Fixed

- Updated the CI-provided setuptools version before dependency auditing so Python 3.11 does not
  fail on the vulnerable version bundled with the hosted runner.
