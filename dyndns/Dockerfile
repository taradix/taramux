FROM python:3.15.3-alpine AS base
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/taramux

RUN apk add --no-cache \
  cronie

RUN pip install domain-connect-dyndns

RUN echo "*/1 * * * * root /usr/bin/flock -n /tmp/ipupdate.lck /usr/local/bin/domain-connect-dyndns update --all --config /config/settings.txt > /proc/1/fd/1 2>/proc/1/fd/2" > /etc/cron.d/domain-connect-dyndns

ENTRYPOINT ["sh", "-c", "test -e /config/settings.txt || echo {} > /config/settings.txt; exec \"$@\"", "sh"]
CMD ["crond", "-f"]
