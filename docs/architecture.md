# Orbit Kit distribution architecture

Orbit Kit is the combined installation entry point for a set of separately maintained Orbit
distributions. It makes the normal installation convenient while preserving clear ownership of
framework behavior. The complete repository ownership map and shared contract policy is in the
[ecosystem architecture guide](ecosystem-architecture.md).

## Package ownership

| Distribution | Owns | Public import or command |
| --- | --- | --- |
| `orbit-core` | Framework runtime, lifecycle, composition, ASGI boundary, Pydantic-backed models and configuration, and scriptable framework operations | Python package `orbit`; command registrations used by `orbit` |
| `orbit-cli` | Interactive terminal control room and operator workflows over Core's public registrations | Command `orbit`, layered over Core operations |
| `orbit-kit` | Versioned default dependency set joining Core, CLI, Pydantic, and server hosts | Python distribution installed with `pip install orbit-kit` |
| `orbit-testing` | Optional in-process application harness, pytest fixtures, and local integration test services | Available through the `orbit-kit[test]` extra; not installed by default |
| Uvicorn, Gunicorn, `uvicorn-worker` | ASGI hosting and worker process execution | External server commands and worker implementation |

Orbit Kit does not copy Core or CLI source. Its wheel contains only the `orbit_kit` distribution
marker; runtime imports remain owned by `orbit-core`. Core is installable on its own for applications
that need the framework runtime without the interactive control room or production server stack.

## Default dependency contract

The default installation must declare compatible version ranges for `orbit-core` and
`orbit-projects-cli` (the distribution built from the `orbit-cli` repository),
plus the Pydantic model layer and supported host dependencies. Uvicorn is available on supported
platforms; Gunicorn and `uvicorn-worker` are conditional on not running native Windows. This is an
install-time bundle, not an API facade. Consumers import framework objects from `orbit` and use
the `orbit` console command provided by the installed CLI layer.

The release versions of Orbit Kit, Core, and CLI must be coordinated. Before publishing a Kit
release, maintainers verify that every declared minimum version exists on the configured package
index and that the selected ranges resolve together. A Kit release must not claim a Core or CLI
feature that is absent from the versions it installs.

Provider packages remain independent. Orbit Kit does not add database, broker, cloud, identity, or
telemetry SDKs to the default environment. An application adds those packages according to its
chosen capabilities and providers.

Application-level testing is a separate optional dependency surface. `orbit-testing` provides the
in-process ASGI harness and lifecycle-managed pytest fixtures; application repositories own their
routes, plugin composition, domain fixtures, and assertions. Package unit tests and provider
contract tests stay in their owning repositories. Installing `orbit-kit[test]` adds the test
helpers without adding them to the default production install.

## Compatibility

- The Core Python namespace remains `orbit`.
- Pydantic stays in Core's public model and configuration boundary; Kit declares it directly so the
  default bundle makes that model dependency explicit.
- The Core command registrations remain available through the `orbit-cli` wrapper.
- Server dependencies are installed by default through Orbit Kit. Core's standalone optional
  server extras remain available to Core-only installations.
- `orbit-testing` is available only from the optional `test` and `dev` extras and does not become a
  default runtime dependency.
- Orbit Kit adds no new runtime behavior and must not shadow modules owned by Core or CLI.

## Dependency relationship

```text
application installation
└── orbit-kit
    ├── orbit-core ── Pydantic
    ├── orbit-cli ─── orbit-core + Textual/CLI dependencies
    ├── Uvicorn
    ├── Gunicorn (POSIX)
    ├── uvicorn-worker (POSIX)
    └── optional orbit-testing[test] via orbit-kit[test]
```

The package index resolves the declared Orbit dependencies. For local development across sibling
repositories, editable installs can be used from the workspace root:

```bash
python -m pip install -e ./orbit-core -e ./orbit-cli -e './orbit-testing[test]' -e './orbit-kit[dev]'
```

Add provider packages separately when an example or application needs them.

## Validation and release

Before release, validate the package metadata, build a wheel and source distribution, inspect that
the wheel contains only the distribution marker and metadata, and install the wheel in a clean
environment. The clean-environment check must verify that Core, CLI, Pydantic, and Uvicorn resolve
on supported platforms; verify Gunicorn and `uvicorn-worker` on POSIX; verify they are omitted on
native Windows; check that `import orbit` comes from `orbit-core`, and that `orbit --help`
exposes Core commands with the interactive no-command behavior from `orbit-cli`.

Package metadata checks cannot prove hosted package availability. Record the exact package-index
versions and commands used for release validation.
