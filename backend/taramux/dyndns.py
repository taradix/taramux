"""Point the host's dynamic DNS records at its public IPv4 address.

The records are A records in zones hosted by Hetzner, updated through its
DNS API whenever the address changes.
"""

import json
import logging
import os
import signal
import sys
import time
from argparse import ArgumentParser
from collections.abc import Callable
from dataclasses import dataclass, field
from ipaddress import IPv4Address
from typing import Protocol
from urllib.request import Request, urlopen

HETZNER_API = "https://api.hetzner.cloud/v1"
IP_URL = "https://api.ipify.org"

logger = logging.getLogger(__name__)


def parse_records(value: str) -> list[tuple[str, str]]:
    """Parse space-separated ``<zone>:<name>`` records, with ``@`` for the zone itself.

    >>> parse_records("taram.ca:@ taram.ca:www")
    [('taram.ca', '@'), ('taram.ca', 'www')]
    """
    records = []
    for record in value.split():
        zone, sep, name = record.partition(":")
        if not (zone and sep and name):
            raise ValueError(f"Expected <zone>:<name>, got {record!r}")
        records.append((zone, name))
    return records


def public_ip(url: str = IP_URL) -> str:
    """The public IPv4 address, as seen by `url`."""
    with urlopen(url, timeout=10) as response:  # noqa: S310
        return str(IPv4Address(response.read().decode().strip()))


class DNS(Protocol):
    def set_a_record(self, zone: str, name: str, ip: str) -> None: ...


@dataclass(frozen=True)
class HetznerDNS:
    """Hetzner's DNS API."""

    token: str
    api: str = HETZNER_API

    def set_records_request(self, zone: str, name: str, ip: str) -> Request:
        """The request replacing the A records of `name` in `zone` with `ip`."""
        return Request(  # noqa: S310
            f"{self.api}/zones/{zone}/rrsets/{name}/A/actions/set_records",
            data=json.dumps({"records": [{"value": ip}]}).encode(),
            headers={"Authorization": f"Bearer {self.token}", "Content-Type": "application/json"},
            method="POST",
        )

    def set_a_record(self, zone: str, name: str, ip: str) -> None:
        with urlopen(self.set_records_request(zone, name, ip), timeout=10):  # noqa: S310
            pass


@dataclass
class Updater:
    """Updates the records when the public address changed since the last update."""

    dns: DNS
    records: list[tuple[str, str]]
    get_ip: Callable[[], str] = public_ip
    last_ip: str | None = field(default=None, init=False)

    def update(self) -> None:
        """Update every record, remembering the address only once they all are."""
        if not self.records:
            return
        ip = self.get_ip()
        if ip == self.last_ip:
            return
        for zone, name in self.records:
            self.dns.set_a_record(zone, name, ip)
            logger.info("Pointed %(name)s.%(zone)s at %(ip)s", {"name": name, "zone": zone, "ip": ip})
        self.last_ip = ip


def main(argv=None):  # pragma: no cover
    """Entry point for the dyndns service."""
    parser = ArgumentParser()
    parser.add_argument("--interval", type=int, default=60)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))

    dns = HetznerDNS(os.environ.get("HETZNER_DNS_TOKEN", ""))
    updater = Updater(dns, parse_records(os.environ.get("DYNDNS_RECORDS", "")))
    while True:
        try:
            updater.update()
        except (OSError, ValueError):
            logger.exception("Failed to update the records")
        time.sleep(args.interval)
