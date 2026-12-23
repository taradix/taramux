Taramux dyndns
==============

Points the A records in ``DYNDNS_RECORDS`` at the host's public IPv4
address, through Hetzner's DNS API, and checks every minute whether it
changed. Each record is ``<zone>:<name>``, with ``@`` for the zone itself.
The records must already exist in the zone. ``HETZNER_DNS_TOKEN`` is an API
token of the Hetzner Console project holding the zones.

Without ``DYNDNS_RECORDS``, it does nothing.
