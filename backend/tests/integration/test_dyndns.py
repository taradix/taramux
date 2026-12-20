"""Integration tests for the dyndns service."""

import json
import os
import time

import pytest
from pytest_xdocker.docker import docker


def dyndns_compose(compose_files, env_file):
    """Docker compose with the project's files and environment."""
    compose = docker.compose().with_env_file(env_file)
    for file in compose_files:
        compose = compose.with_file(file)
    return compose


@pytest.fixture(scope="module")
def dyndns_image(compose_files, env_file):
    """The dyndns image, built from source unless IMAGE_TAG is set."""
    image_tag = os.environ.get("IMAGE_TAG")
    if not image_tag:
        dyndns_compose(compose_files, env_file).build("dyndns").execute()
    return f"ghcr.io/taradix/taramux-dyndns:{image_tag or 'dev'}"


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
    run = dyndns_compose(compose_files, env_file).run("dyndns")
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


def test_dyndns_creates_empty_settings(dyndns_image, tmp_path):
    """The dyndns service should create empty settings when there are none."""
    docker.run(dyndns_image).with_remove().with_volume(tmp_path, "/config").with_command("true").execute()

    assert (tmp_path / "settings.txt").read_text(encoding="ascii").strip() == "{}"


def test_dyndns_keeps_existing_settings(dyndns_image, tmp_path):
    """The dyndns service should leave existing settings untouched."""
    settings = tmp_path / "settings.txt"
    settings.write_text('{"test": {}}', encoding="ascii")

    docker.run(dyndns_image).with_remove().with_volume(tmp_path, "/config").with_command("true").execute()

    assert settings.read_text(encoding="ascii") == '{"test": {}}'
