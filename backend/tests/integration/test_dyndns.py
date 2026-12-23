"""Integration tests for the dyndns service."""

import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pytest
from pytest_xdocker.docker import docker


@pytest.fixture(scope="module")
def dyndns_image(compose):
    """The dyndns image, built from source unless IMAGE_TAG is set."""
    image_tag = os.environ.get("IMAGE_TAG")
    if not image_tag:
        compose.build("dyndns").execute()
    return f"ghcr.io/taradix/taramux-dyndns:{image_tag or 'dev'}"


@pytest.fixture
def fake_api():
    """Fake public address and Hetzner DNS API, recording the updates and failing the first `fail` of them."""

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            self._reply(200, b"203.0.113.7")

        def do_POST(self):
            body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            server.updates.append((self.path, self.headers["Authorization"], body))
            failing = server.fail > 0
            server.fail -= 1
            self._reply(500 if failing else 201, b"{}")

        def _reply(self, status, body):
            self.send_response(status)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("0.0.0.0", 0), Handler)  # noqa: S104
    server.updates = []
    server.fail = 0
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield server
    server.shutdown()


def run_dyndns(image, api, command, records="taram.ca:@ taram.ca:www"):
    url = f"http://host.docker.internal:{api.server_address[1]}"
    return (
        docker.run(image)
        .with_remove()
        .with_optionals("--add-host", "host.docker.internal:host-gateway")
        .with_env("DYNDNS_RECORDS", records)
        .with_env("HETZNER_DNS_TOKEN", "token")
        .with_env("HETZNER_API", url)
        .with_env("DYNDNS_IP_URL", url)
        .with_command("sh", "-c", command)
        .execute(capture_output=True, universal_newlines=True)
    )


def test_dyndns_updates_each_record(dyndns_image, fake_api):
    """The dyndns service should point each record at the public address."""
    run_dyndns(dyndns_image, fake_api, "dyndns-update")

    assert fake_api.updates == [
        ("/zones/taram.ca/rrsets/@/A/actions/set_records", "Bearer token", {"records": [{"value": "203.0.113.7"}]}),
        ("/zones/taram.ca/rrsets/www/A/actions/set_records", "Bearer token", {"records": [{"value": "203.0.113.7"}]}),
    ]


def test_dyndns_skips_unchanged_address(dyndns_image, fake_api):
    """The dyndns service should not update the records again for the same address."""
    run_dyndns(dyndns_image, fake_api, "dyndns-update && dyndns-update", records="taram.ca:@")

    assert len(fake_api.updates) == 1


def test_dyndns_retries_after_failure(dyndns_image, fake_api):
    """The dyndns service should update the records again after a failed update."""
    fake_api.fail = 1
    run_dyndns(dyndns_image, fake_api, "dyndns-update; dyndns-update", records="taram.ca:@")

    assert len(fake_api.updates) == 2
