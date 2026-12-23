FROM ghcr.io/home-operations/bazarr:1.6.3@sha256:5afbb62d26aab61e98f0e238176d0d0e06618c17f48e02a7c201262de2bfe1a9

USER root
RUN apk upgrade --no-cache glib
USER nobody:nogroup

COPY licenses/ /usr/share/licenses/dockerfiles/

LABEL org.opencontainers.image.authors="zekihan@noqer.com" \
    org.opencontainers.image.url="https://noqer.com/" \
    org.opencontainers.image.documentation="https://github.com/zekihan/dockerfiles/tree/main/bazarr" \
    org.opencontainers.image.source="https://github.com/zekihan/dockerfiles" \
    org.opencontainers.image.vendor="Zekihan AZMAN" \
    org.opencontainers.image.licenses="GPL-3.0-only AND Apache-2.0" \
    org.opencontainers.image.title="bazarr" \
    org.opencontainers.image.description="Home Operations Bazarr with the Alpine GLib security update."
