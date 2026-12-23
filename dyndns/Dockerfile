FROM alpine:3.25
# Links the ghcr package to the repository.
LABEL org.opencontainers.image.source=https://github.com/taradix/taramux

RUN apk add --no-cache curl

COPY dyndns-update /usr/local/bin/

CMD ["sh", "-c", "trap 'exit 0' TERM; while :; do dyndns-update; sleep 60 & wait $!; done"]
