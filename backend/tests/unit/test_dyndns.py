"""Unit tests for the dyndns module."""

import json
from unittest.mock import call, create_autospec

import pytest

from taramux.dyndns import HetznerDNS, Updater, parse_records


@pytest.fixture
def dns():
    """Mock of the Hetzner DNS API, with its signature."""
    return create_autospec(HetznerDNS, instance=True)


def test_updater_updates_each_record(dns):
    """The updater should point each record at the public address."""
    Updater(dns, [("taram.ca", "@"), ("taram.ca", "www")], lambda: "203.0.113.7").update()

    assert dns.set_a_record.call_args_list == [
        call("taram.ca", "@", "203.0.113.7"),
        call("taram.ca", "www", "203.0.113.7"),
    ]


def test_updater_skips_unchanged_address(dns):
    """The updater should not update the records again for the same address."""
    updater = Updater(dns, [("taram.ca", "@")], lambda: "203.0.113.7")
    updater.update()
    updater.update()

    assert dns.set_a_record.call_count == 1


def test_updater_retries_after_failure(dns):
    """The updater should update the records again after a failed update."""
    dns.set_a_record.side_effect = [OSError("Service unavailable"), None]
    updater = Updater(dns, [("taram.ca", "@")], lambda: "203.0.113.7")
    with pytest.raises(OSError):
        updater.update()
    updater.update()

    assert dns.set_a_record.call_count == 2


def test_updater_without_records(dns):
    """The updater should not look up the address without records."""
    Updater(dns, [], lambda: pytest.fail("looked up the address")).update()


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
