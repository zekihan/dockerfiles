FROM docker.io/gotenberg/gotenberg:9.16.0@sha256:bb1516dc41ef6cfdea4a38101db56613d21238c6e7bd4cc0066c054a83634c1d

# renovate: datasource=deb depName=chromium registryUrl=https://deb.debian.org/debian-security?suite=trixie-security&components=main&binaryArch=amd64
ARG CHROMIUM_VERSION=156.0.8078.159-1~deb13u1

USER root
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        "chromium=$CHROMIUM_VERSION" "chromium-common=$CHROMIUM_VERSION" \
    && rm -rf /var/lib/apt/lists/*
USER gotenberg

COPY licenses/ /usr/share/licenses/dockerfiles/

LABEL org.opencontainers.image.authors="zekihan@noqer.com" \
    org.opencontainers.image.url="https://noqer.com/" \
    org.opencontainers.image.documentation="https://github.com/zekihan/dockerfiles/tree/main/gotenberg" \
    org.opencontainers.image.source="https://github.com/zekihan/dockerfiles" \
    org.opencontainers.image.vendor="Zekihan AZMAN" \
    org.opencontainers.image.licenses="MIT" \
    org.opencontainers.image.title="gotenberg" \
    org.opencontainers.image.description="Gotenberg 8 with Debian security updates for Chromium."
