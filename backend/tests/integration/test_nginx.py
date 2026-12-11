"""Integration tests for the nginx service."""

from http.client import HTTPConnection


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
