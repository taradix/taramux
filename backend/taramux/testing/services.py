"""Service fixtures for the compose services."""

import os
import ssl
from http.client import HTTPSConnection

import pytest
from pytest_xdocker.compose import ComposeServer, PullPolicy
from pytest_xdocker.docker import docker


@pytest.fixture(scope="session")
def env_vars(compose_project_name):
    """Environment variables for the services."""
    return {
        "COMPOSE_PROJECT_NAME": compose_project_name,
        "SERVER_HOSTNAME": "test.local",
        "CERT_SELF_SIGNED": "1",
        "CERT_RELOAD_INTERVAL": "1",
    }


@pytest.fixture(scope="session")
def env_file(env_vars, request):
    """Environment file containing `env_vars`.

    Cached for troubleshooting purposes.
    """
    env_file = request.config.cache.mkdir("taramux") / "env"
    with env_file.open("w") as f:
        for k, v in env_vars.items():
            f.write(f"{k}={v}\n")

    return env_file


@pytest.fixture(scope="session")
def compose_files(request):
    """Compose files, built from source or for the prebuilt images tagged IMAGE_TAG."""
    return [request.config.rootpath.parent / "compose.yml"]


@pytest.fixture(scope="session")
def compose(compose_files, env_file):
    """Docker compose command with the compose files and environment file."""
    command = docker.compose().with_env_file(env_file)
    for file in compose_files:
        command = command.with_file(file)
    return command


@pytest.fixture(scope="session")
def certbot_service(compose_files, env_file, process):
    """Certbot service fixture, with a self-signed dev cert."""
    image_tag = os.environ.get("IMAGE_TAG")
    server = ComposeServer(
        "Ready",
        env_file=env_file,
        compose_files=compose_files,
        build=not image_tag,
        pull=PullPolicy.MISSING if image_tag else None,
        process=process,
    )
    with server.run("certbot") as service:
        yield service


@pytest.fixture(scope="session")
def nginx_service(compose_files, env_file, process):
    """Nginx service fixture."""
    image_tag = os.environ.get("IMAGE_TAG")
    server = ComposeServer(
        "start worker process",
        env_file=env_file,
        compose_files=compose_files,
        build=not image_tag,
        pull=PullPolicy.MISSING if image_tag else None,
        process=process,
    )
    with server.run("nginx") as service:
        yield service


@pytest.fixture
def nginx_client(nginx_service):
    """Client to the nginx service fixture, over the self-signed dev cert."""
    client = HTTPSConnection(nginx_service.ip, timeout=5, context=ssl._create_unverified_context())  # noqa: S323
    yield client
    client.close()
