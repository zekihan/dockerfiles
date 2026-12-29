FROM ghcr.io/home-operations/sonarr:5.0.0.3250@sha256:9a52797ff6fab7948b1b36bb11873d118b48484100d7f8e512f71db742965fcf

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
