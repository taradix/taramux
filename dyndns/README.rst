Taramux dyndns
==============

IMAGE_TAG=$(git rev-parse HEAD) docker compose run -it --rm dyndns /usr/local/bin/domain-connect-dyndns setup --domain [DOMAIN]
