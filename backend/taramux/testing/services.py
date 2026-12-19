"""Service fixtures for the compose services."""

import os
import ssl
from http.client import HTTPSConnection
from subprocess import run

import pytest
from pytest_xdocker.compose import ComposeServer, PullPolicy


@pytest.fixture(scope="session")
def env_vars():
    """Environment variables for the services."""
    return {
        "SERVER_HOSTNAME": "test.local",
        "CERT_SELF_SIGNED": "1",
        "CERT_RELOAD_INTERVAL": "1",
        "COMPOSE_PROFILES": "frontend",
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


@pytest.fixture(scope="session")
def morbo_env_file(env_vars, request):
    """Environment file for morbo's nginx, on its own host ports so it runs beside the other tests'."""
    env_file = request.config.cache.mkdir("taramux") / "morbo-env"
    morbo_vars = {
        **env_vars,
        "HTTP_PORT": "18080",
        "HTTPS_PORT": "18443",
        "PROBE_HTPASSWD": "probe:{PLAIN}secret",
    }
    env_file.write_text("".join(f"{k}={v}\n" for k, v in morbo_vars.items()))
    return env_file


@pytest.fixture(scope="session")
def morbo_nginx_service(morbo_env_file, process, request):
    """Nginx service fixture with morbo's compose file, and the external networks it joins."""
    root = request.config.rootpath.parent
    for network in ["taramx_default", "taraprobe_default"]:
        if run(["docker", "network", "inspect", network], capture_output=True).returncode:  # noqa: S603, S607
            run(["docker", "network", "create", network], check=True, capture_output=True)  # noqa: S603, S607
    image_tag = os.environ.get("IMAGE_TAG")
    server = ComposeServer(
        "start worker process",
        project="taramux-morbo-test",
        env_file=morbo_env_file,
        compose_files=[root / "compose.yml", root / "compose.morbo.yml"],
        build=not image_tag,
        pull=PullPolicy.MISSING if image_tag else None,
        process=process,
    )
    with server.run("nginx") as service:
        yield service


@pytest.fixture
def morbo_nginx_client(morbo_nginx_service):
    """Client to morbo's nginx, over the self-signed dev cert."""
    client = HTTPSConnection(morbo_nginx_service.ip, timeout=5, context=ssl._create_unverified_context())  # noqa: S323
    yield client
    client.close()
