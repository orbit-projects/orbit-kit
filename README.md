# Orbit Kit

`orbit-kit` is the convenient default installation for the Orbit Python framework. It installs the
existing Orbit packages together so an application gets the framework core, its Pydantic-backed
types and configuration, server dependencies, and the interactive command line interface with one
dependency declaration.

```bash
# Run from the Orbit workspace root after checking out these sibling repositories.
python -m pip install -e ./orbit-core -e ./orbit-cli -e ./orbit-kit
```

Orbit Kit is an umbrella distribution. The framework implementation remains in `orbit-core`; this
repository does not copy or replace Core's source. Applications continue to import `orbit`:

```python
from orbit import Application, ApplicationConfig
from orbit.runtime import Runtime

application = Application(ApplicationConfig(name="orders"))
runtime = Runtime(application)
```

The `orbit` command combines Core's scriptable operations with the interactive control room from
`orbit-cli`. Uvicorn is available for development hosting. Gunicorn and `uvicorn-worker` are
included for supervised production hosting.

## What the default install includes

- **Framework core and public types:** `orbit-core` owns application composition, lifecycle,
  dependency injection, runtime and ASGI behavior, Pydantic models, and the stable `orbit` import
  namespace.
- **CLI:** `orbit-cli` layers its interactive operator control room over Core's command
  registrations. Core remains independent of the Textual user interface.
- **Server dependencies:** Uvicorn, Gunicorn, and `uvicorn-worker` are direct default dependencies
  so both development and production hosts are available after installation.
- **Pydantic:** declared directly by this distribution and used by Core for validated public
  configuration, state, and domain-neutral framework models.

Orbit Kit does not bundle provider integrations. Database drivers, brokers, cloud SDKs, identity
providers, and telemetry exporters remain separately installed packages.

Orbit Kit supports Python 3.11 through 3.14. The package is in alpha; review the
[changelog](CHANGELOG.md) and the compatibility guidance for any optional packages when upgrading.

## Test an application

Install the optional testing extra when writing application-level tests:

```bash
# Run from the Orbit workspace root after checking out these sibling repositories.
python -m pip install \
  -e ./orbit-core -e ./orbit-cli -e './orbit-kit[test]' -e './orbit-testing[test]'
```

This installs `orbit-testing` with its pytest support. In your application's
`tests/conftest.py`, enable its fixtures and override `orbit_application` to build your real
composition root:

```python
import pytest
from orbit import Application, ApplicationConfig
from orbit.asgi import Response

pytest_plugins = ["orbit_testing.pytest_plugin"]


@pytest.fixture
def orbit_application():
    app = Application(ApplicationConfig(name="orders"))

    @app.router.route("/health", name="health")
    async def health(request):
        return Response.json({"status": "ok"})

    return app
```

Tests use the function-scoped `orbit_client` fixture to send in-process ASGI requests while
managing application startup and shutdown. The testing tools are optional and do not enter the
default runtime dependency set. See the
[`orbit-testing` application guide](https://github.com/orbit-projects/orbit-testing#application-level-pytest-fixtures)
for lifecycle and transport limits.

## Development

Orbit Kit owns only the combined installation metadata and its documentation. Make Core changes in
`orbit-core`, CLI changes in `orbit-cli`, and application test helper changes in `orbit-testing`,
following those repositories' contribution guides. For a local workspace, check out these packages
as siblings of this repository:

```text
orbit/
├── orbit-core/
├── orbit-cli/
├── orbit-testing/
└── orbit-kit/
```

The package boundary and release expectations are described in
[the distribution architecture](docs/architecture.md),
[ecosystem ownership map](docs/ecosystem-architecture.md), and
[contribution guide](CONTRIBUTING.md).

### Release readiness

Before publishing Orbit Kit, verify the exact bundle revision and its built artifacts:

- Require hosted Python 3.11–3.14 CI, dependency audit, wheel/source builds, and package inspection
  on the candidate commit. Inspect metadata and archive contents, including the `orbit` namespace,
  license, supported Python range, and absence of workspace-only paths.
- Resolve the declared Core and CLI version ranges together with Pydantic and server-host
  dependencies. Test the built Kit distribution in a clean environment against the intended
  published Core/CLI versions; editable sibling checkouts validate development composition, not
  the published package-index resolution.
- Exercise the default install and `test` extra separately. Confirm provider integrations remain
  optional and that `orbit-testing` is not a default runtime dependency.
- Check that the combined `orbit` command includes Core operations and CLI's interactive control
  room, and that Core remains the implementation owner for framework runtime behavior. Preserve
  the documented development versus supervised production host distinction.
- Align version metadata, changelog, README compatibility claims, and release order with the Core
  and CLI ranges. Report registry resolution and hosted evidence separately from local package
  builds; do not imply a publication has occurred without registry evidence.

## License

Orbit Kit is licensed under Apache-2.0. See [LICENSE](LICENSE).
