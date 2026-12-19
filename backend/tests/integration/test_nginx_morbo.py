"""Integration tests for nginx with morbo's compose file."""

from base64 import b64encode

import pytest

AUTHORIZATION = {"Authorization": "Basic " + b64encode(b"probe:secret").decode()}


def status(client, path, headers=None):
    """Status of a GET of path."""
    client.request("GET", path, headers=headers or {})
    response = client.getresponse()
    response.read()
    return response.status


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Basic " + b64encode(b"probe:wrong").decode()}])
def test_morbo_nginx_requires_the_probe_password(morbo_nginx_client, headers):
    """Morbo's nginx should refuse the probe without its password."""
    assert status(morbo_nginx_client, "/federate", headers) == 401


def test_morbo_nginx_passes_the_probe_with_its_password(morbo_nginx_client):
    """Morbo's nginx should pass the probe on with its password, to a probe the tests don't run."""
    assert status(morbo_nginx_client, "/federate?match[]=up", AUTHORIZATION) == 502


def test_morbo_nginx_serves_nothing_else(morbo_nginx_client):
    """Morbo's nginx should only serve the probe's federation, even with its password."""
    assert status(morbo_nginx_client, "/api/v1/query?query=up", AUTHORIZATION) == 404
