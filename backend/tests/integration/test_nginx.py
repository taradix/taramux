"""Integration tests for the nginx service."""

import socket
import ssl
from http.client import HTTPConnection

from hamcrest import equal_to, is_not
from pytest_xdocker.docker import docker
from pytest_xdocker.retry import retry


def test_nginx_redirects_http_to_https(nginx_service):
    """The nginx service should redirect HTTP to HTTPS."""
    client = HTTPConnection(nginx_service.ip, timeout=5)
    client.request("GET", "/test")
    response = client.getresponse()

    assert response.status == 301
    assert response.headers["location"] == f"https://{nginx_service.ip}/test"


def test_nginx_proxies_frontend(nginx_client):
    """The nginx service should proxy the default server to the frontend."""
    nginx_client.request("GET", "/")
    response = nginx_client.getresponse()

    assert response.status == 200
    assert "text/html" in response.headers["content-type"]


def test_nginx_sets_hsts_with_preload(nginx_client):
    """The nginx service should send a preload-eligible HSTS header."""
    nginx_client.request("GET", "/")
    response = nginx_client.getresponse()
    response.read()

    assert (
        response.headers["strict-transport-security"]
        == "max-age=31536000; includeSubDomains; preload"
    )


def test_nginx_sets_content_security_policy(nginx_client):
    """The nginx service should send a Content-Security-Policy header."""
    nginx_client.request("GET", "/")
    response = nginx_client.getresponse()
    response.read()

    assert "default-src 'self'" in response.headers["content-security-policy"]


def test_nginx_omits_deprecated_xss_protection(nginx_client):
    """The nginx service should not send the deprecated X-XSS-Protection header."""
    nginx_client.request("GET", "/")
    response = nginx_client.getresponse()
    response.read()

    assert response.headers["x-xss-protection"] is None


def _served_cert(ip):
    context = ssl._create_unverified_context()  # noqa: S323
    with socket.create_connection((ip, 443), timeout=10) as sock, context.wrap_socket(sock) as tls:
        return tls.getpeercert(binary_form=True)


def test_nginx_reloads_on_cert_change(nginx_service, certbot_service):
    """nginx should pick up a rotated certificate without a Docker-socket signal."""
    before = _served_cert(nginx_service.ip)

    # Overwrite the served certificate directly on the shared volume, bypassing
    # the deploy-hook, so only the in-container watcher can trigger the reload.
    rotate = (
        "openssl req -x509 -newkey rsa:2048 -nodes -days 1 "
        "-subj /CN=rotated.test.local "
        "-keyout /etc/letsencrypt/live/privkey.pem "
        "-out /etc/letsencrypt/live/fullchain.pem"
    )
    docker.exec_(certbot_service.name).with_command("sh", "-c", rotate).execute()

    retry(_served_cert, nginx_service.ip).until(is_not(equal_to(before)))
