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
"""Exercise the public Orbit Testing fixtures with a composed Orbit application."""


async def test_application_test_client_exercises_composed_asgi_route(orbit_client) -> None:
    """The optional application test extra drives an application through its ASGI boundary."""
    response = await orbit_client.request("GET", "/health")

    assert response.status == 200
    assert response.json() == {"status": "ok"}
