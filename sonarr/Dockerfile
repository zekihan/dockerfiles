FROM ghcr.io/home-operations/sonarr:4.0.20.3012@sha256:1f19eb5e0f421418c1a956bbe01310a0141423afe28bd9a4b1dcb8629ff2bce2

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
