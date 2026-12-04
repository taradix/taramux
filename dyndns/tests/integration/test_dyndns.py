"""Integration tests for the dyndns service."""

import json
import os
import time

from pytest_xdocker.docker import docker


def test_dyndns(compose_files, env_file, tmp_path):
    """The dyndns service should do nothing when records are up to date."""
    settings = tmp_path / "test-settings.txt"
    settings.write_text(
        json.dumps({
            "test": {
                "ip": {
                    "IPv4": "127.0.0.1",
                },
                "protocols": ["IPv4"],
                "last_success": time.time(),
                "provider_name": "test",
                "url_api": "http://localhost:8000",
            },
        }),
        encoding="ascii",
    )
    compose = docker.compose().with_env_file(env_file)
    for file in compose_files:
        compose = compose.with_file(file)
    run = compose.run("dyndns")
    if not os.environ.get("IMAGE_TAG"):
        run = run.with_build()
    output = (
        run
        .with_remove()
        .with_volume(
            settings,
            "/test-settings.txt",
        )
        .with_command(
            "/usr/local/bin/domain-connect-dyndns",
            "status",
            "--all",
            "--config",
            "/test-settings.txt",
        )
        .execute(capture_output=True, universal_newlines=True)
    )
    assert "Last DNS succesful update" in output.stdout
