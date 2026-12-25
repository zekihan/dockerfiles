FROM ghcr.io/home-operations/sonarr:5.0.0.3190@sha256:fe7ae20ae8230a13bf1cc6998cc322fbbc7c58b1fb898bf73e8beda7c98f8843

USER root
RUN apk upgrade --no-cache brotli-libs
USER nobody:nogroup

COPY licenses/ /usr/share/licenses/dockerfiles/

LABEL org.opencontainers.image.authors="zekihan@noqer.com" \
    org.opencontainers.image.url="https://noqer.com/" \
    org.opencontainers.image.documentation="https://github.com/zekihan/dockerfiles/tree/main/sonarr" \
    org.opencontainers.image.source="https://github.com/zekihan/dockerfiles" \
    org.opencontainers.image.vendor="Zekihan AZMAN" \
    org.opencontainers.image.licenses="GPL-3.0-only AND Apache-2.0" \
    org.opencontainers.image.title="sonarr" \
    org.opencontainers.image.description="Home Operations Sonarr with the Alpine Brotli security update."
