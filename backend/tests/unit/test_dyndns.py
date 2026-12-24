"""Unit tests for the dyndns module."""

import json

import pytest

from taramux.dyndns import HetznerDNS, Updater, parse_records


class FakeDNS:
    """Records the updates, failing the first `fail` of them."""

    def __init__(self, fail=0):
        self.updates = []
        self.fail = fail

    def set_a_record(self, zone, name, ip):
        self.updates.append((zone, name, ip))
        if self.fail:
            self.fail -= 1
            raise OSError("Service unavailable")


def test_updater_updates_each_record():
    """The updater should point each record at the public address."""
    dns = FakeDNS()
    Updater(dns, [("taram.ca", "@"), ("taram.ca", "www")], lambda: "203.0.113.7").update()

    assert dns.updates == [("taram.ca", "@", "203.0.113.7"), ("taram.ca", "www", "203.0.113.7")]


def test_updater_skips_unchanged_address():
    """The updater should not update the records again for the same address."""
    dns = FakeDNS()
    updater = Updater(dns, [("taram.ca", "@")], lambda: "203.0.113.7")
    updater.update()
    updater.update()

    assert len(dns.updates) == 1


def test_updater_retries_after_failure():
    """The updater should update the records again after a failed update."""
    dns = FakeDNS(fail=1)
    updater = Updater(dns, [("taram.ca", "@")], lambda: "203.0.113.7")
    with pytest.raises(OSError):
        updater.update()
    updater.update()

    assert len(dns.updates) == 2


def test_updater_without_records():
    """The updater should not look up the address without records."""
    Updater(FakeDNS(), [], lambda: pytest.fail("looked up the address")).update()


def test_parse_records_rejects_missing_name():
    """Parsing should reject a record without a name."""
    with pytest.raises(ValueError, match="<zone>:<name>"):
        parse_records("taram.ca")


def test_hetzner_set_records_request():
    """The request should replace the A records of the name with the address."""
    request = HetznerDNS("token", "https://api.test").set_records_request("taram.ca", "@", "203.0.113.7")

    assert request.method == "POST"
    assert request.full_url == "https://api.test/zones/taram.ca/rrsets/@/A/actions/set_records"
    assert request.get_header("Authorization") == "Bearer token"
    assert json.loads(request.data) == {"records": [{"value": "203.0.113.7"}]}
