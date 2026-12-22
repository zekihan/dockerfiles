FROM docker.io/flaresolverr/flaresolverr:v3.5.2@sha256:c80ae007ce2ccdcd217a12426e4f039ef763ff90738c808d38810c3e59323767 AS upstream

# Stand-ins for packages Chromium only pulls in for GPU rendering and icons, as upstream does.
FROM docker.io/library/python:3.15-slim-trixie@sha256:614f36057c9e5cc2d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f AS stand-ins
RUN set -eu; \
    for name in libgl1-mesa-dri adwaita-icon-theme; do \
        mkdir -p "/pkg/$name/DEBIAN"; \
        printf 'Package: %s\nVersion: 99.0.0\nArchitecture: all\nMaintainer: none\nDescription: Stand-in for %s\n' \
            "$name" "$name" > "/pkg/$name/DEBIAN/control"; \
        dpkg-deb --build "/pkg/$name" "/$name.deb"; \
    done

FROM docker.io/library/python:3.15-slim-trixie@sha256:614f36057c9e5cc2d5e0f537d9e6986170e27bc010d05aefe969ab3e11da9f5f AS final

# Bumping this rebuilds the image, which also picks up every other Debian fix.
# renovate: datasource=deb depName=chromium registryUrl=https://deb.debian.org/debian-security?suite=trixie-security&components=main&binaryArch=amd64
ARG CHROMIUM_VERSION=156.0.8078.159-1~deb13u1

COPY --from=stand-ins /*.deb /tmp/
WORKDIR /app
RUN set -eu; \
    dpkg -i /tmp/*.deb; \
    rm /tmp/*.deb; \
    apt-get update; \
    apt-get upgrade -y; \
    apt-get install -y --no-install-recommends \
        "chromium=$CHROMIUM_VERSION" "chromium-common=$CHROMIUM_VERSION" "chromium-driver=$CHROMIUM_VERSION" \
        dumb-init xauth xvfb; \
    rm -rf /var/lib/apt/lists/*; \
    useradd --home-dir /app --shell /bin/sh --uid 1000 flaresolverr; \
    install -d -o flaresolverr -g flaresolverr /config; \
    install -o flaresolverr -g flaresolverr "$(readlink -f /usr/bin/chromedriver)" chromedriver; \
    chown flaresolverr:flaresolverr .

COPY --from=upstream /app/requirements.txt ./
# Upstream pins an older certifi. Selenium's own driver downloader is not used here:
# FlareSolverr passes the driver installed above.
# renovate: datasource=pypi depName=certifi
ARG CERTIFI_VERSION=2026.10.18
RUN set -eu; \
    sed -i "s/^certifi==.*/certifi==$CERTIFI_VERSION/" requirements.txt; \
    pip install --no-cache-dir --root-user-action=ignore -r requirements.txt; \
    find "$(python -c 'import selenium; print(selenium.__path__[0])')" -name 'selenium-manager*' -delete
COPY --from=upstream /package.json /package.json
COPY --from=upstream /app/*.py ./
COPY --from=upstream /app/bottle_plugins/ ./bottle_plugins/
COPY --from=upstream /app/undetected_chromedriver/ ./undetected_chromedriver/
COPY licenses/ /usr/share/licenses/dockerfiles/

USER flaresolverr
RUN mkdir -p "/app/.config/chromium/Crash Reports/pending"

EXPOSE 8191 8192

LABEL org.opencontainers.image.authors="zekihan@noqer.com" \
    org.opencontainers.image.url="https://noqer.com/" \
    org.opencontainers.image.documentation="https://github.com/zekihan/dockerfiles/tree/main/flaresolverr" \
    org.opencontainers.image.source="https://github.com/zekihan/dockerfiles" \
    org.opencontainers.image.vendor="Zekihan AZMAN" \
    org.opencontainers.image.licenses="MIT AND BSD-3-Clause" \
    org.opencontainers.image.title="flaresolverr" \
    org.opencontainers.image.description="Upstream FlareSolverr on Debian 13 with a current Chromium."

ENTRYPOINT ["/usr/bin/dumb-init", "--"]
CMD ["/usr/local/bin/python", "-u", "/app/flaresolverr.py"]
