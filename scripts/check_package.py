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
"""Check built Orbit Kit archives for distribution identity and source ownership."""

from __future__ import annotations

import argparse
import email.parser
import tarfile
from pathlib import Path
from zipfile import ZipFile

_REQUIRED = {
    "orbit-core",
    "orbit-projects-cli",
    "pydantic",
    "uvicorn",
    "gunicorn",
    "uvicorn-worker",
}


def _require_metadata(metadata: str, archive: Path) -> None:
    message = email.parser.Parser().parsestr(metadata)
    if message.get("Name", "").lower() != "orbit-kit":
        raise ValueError(f"{archive.name} does not identify the orbit-kit distribution.")
    requirements = {
        item.split(";", maxsplit=1)[0]
        .split("[", maxsplit=1)[0]
        .split(">", maxsplit=1)[0]
        .split("<", maxsplit=1)[0]
        .split("=", maxsplit=1)[0]
        .strip()
        .lower()
        .replace("_", "-")
        for item in message.get_all("Requires-Dist", [])
    }
    missing = sorted(_REQUIRED - requirements)
    if missing:
        raise ValueError(f"{archive.name} is missing default dependencies: {missing}")


def check_wheel(archive: Path) -> None:
    """Check wheel metadata and ensure Core and CLI implementation modules are not copied."""
    with ZipFile(archive) as wheel:
        names = wheel.namelist()
        metadata_paths = [name for name in names if name.endswith(".dist-info/METADATA")]
        if len(metadata_paths) != 1:
            raise ValueError(f"{archive.name} must contain one wheel METADATA file.")
        _require_metadata(wheel.read(metadata_paths[0]).decode("utf-8"), archive)
        if any(name.startswith(("orbit/", "orbit_cli/")) for name in names):
            raise ValueError(f"{archive.name} duplicates modules owned by orbit-core or orbit-cli.")
        if "orbit_kit/__init__.py" not in names:
            raise ValueError(f"{archive.name} is missing the Orbit Kit distribution marker.")


def check_sdist(archive: Path) -> None:
    """Check source metadata and ensure the archive contains no copied Core or CLI sources."""
    with tarfile.open(archive, "r:gz") as source:
        names = source.getnames()
        metadata_names = [name for name in names if name.endswith("/PKG-INFO")]
        if len(metadata_names) != 1:
            raise ValueError(f"{archive.name} must contain one PKG-INFO file.")
        metadata_file = source.extractfile(metadata_names[0])
        if metadata_file is None:
            raise ValueError(f"{archive.name} has unreadable package metadata.")
        _require_metadata(metadata_file.read().decode("utf-8"), archive)
        if any("/src/orbit/" in f"/{name}" or "/src/orbit_cli/" in f"/{name}" for name in names):
            raise ValueError(f"{archive.name} duplicates modules owned by orbit-core or orbit-cli.")


def main() -> int:
    """Validate every wheel and source archive in a build directory."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", type=Path, help="Directory containing wheel and source archives")
    args = parser.parse_args()

    wheels = sorted(args.dist.glob("*.whl"))
    sdists = sorted(args.dist.glob("*.tar.gz"))
    if not wheels or not sdists:
        raise SystemExit("Expected at least one wheel and one .tar.gz source archive.")
    for archive in wheels:
        check_wheel(archive)
    for archive in sdists:
        check_sdist(archive)
    print(f"Validated {len(wheels)} wheel(s) and {len(sdists)} source archive(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
