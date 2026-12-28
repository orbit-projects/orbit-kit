# Copyright 2026-present Orbit Contributors.
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
"""Verify the default Orbit Kit bundle and its source ownership boundary."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path

_ROOT = Path(__file__).resolve().parents[1]


def test_default_dependencies_include_core_cli_types_and_platform_safe_hosts() -> None:
    """One Orbit Kit install supplies hosts with platform-safe Gunicorn markers."""
    with (_ROOT / "pyproject.toml").open("rb") as manifest_file:
        manifest = tomllib.load(manifest_file)

    project = manifest["project"]
    names = {
        re.split(r"[<>=!~;\[]", requirement, maxsplit=1)[0].strip().lower().replace("_", "-")
        for requirement in project["dependencies"]
    }

    assert project["name"] == "orbit-kit"
    assert {
        "orbit-core",
        "orbit-projects-cli",
        "pydantic",
        "uvicorn",
        "gunicorn",
        "uvicorn-worker",
    } <= names
    assert any(
        requirement.startswith("gunicorn>=") and "sys_platform != 'win32'" in requirement
        for requirement in project["dependencies"]
    )
    assert any(
        requirement.startswith("uvicorn-worker>=") and "sys_platform != 'win32'" in requirement
        for requirement in project["dependencies"]
    )


def test_kit_wheel_does_not_duplicate_core_or_cli_modules() -> None:
    """The bundle owns metadata only; implementation remains in its component distributions."""
    with (_ROOT / "pyproject.toml").open("rb") as manifest_file:
        manifest = tomllib.load(manifest_file)

    assert manifest["tool"]["hatch"]["build"]["targets"]["wheel"]["packages"] == ["src/orbit_kit"]
    assert (_ROOT / "src" / "orbit_kit" / "py.typed").is_file()
    assert not (_ROOT / "src" / "orbit").exists()


def test_application_test_stack_is_optional() -> None:
    """Application testing helpers are available without entering the default runtime."""
    with (_ROOT / "pyproject.toml").open("rb") as manifest_file:
        manifest = tomllib.load(manifest_file)

    project = manifest["project"]
    default_names = {
        re.split(r"[<>=!~;\[]", requirement, maxsplit=1)[0].strip().lower().replace("_", "-")
        for requirement in project["dependencies"]
    }
    extras = project["optional-dependencies"]

    assert "orbit-testing" not in default_names
    assert any(requirement.startswith("orbit-testing[test]") for requirement in extras["test"])
    assert any(requirement.startswith("orbit-testing[test]") for requirement in extras["dev"])
