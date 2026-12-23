FROM docker.io/library/golang:1.27-alpine@sha256:8a75a689dd0c842764e6df05ff6d8a06fd2c2824f3668352f747bef28e6b39fa AS build

# v2.3.0
ARG EXPORTARR_REVISION=367f6031dfefeba87b88be55f5780267cb143975
ARG EXPORTARR_SHA256=418c5c729420a04cb350187771dd9897c6ddd4b0a615c027b7fd3103a02bc14e
ENV CGO_ENABLED=0 GOTOOLCHAIN=local

WORKDIR /src
RUN apk add --no-cache ca-certificates curl tini-static \
    && curl -fsSL --retry 3 "https://codeload.github.com/onedr0p/exportarr/tar.gz/$EXPORTARR_REVISION" -o /tmp/exportarr.tar.gz \
    && echo "$EXPORTARR_SHA256  /tmp/exportarr.tar.gz" | sha256sum -c - \
    && tar -xzf /tmp/exportarr.tar.gz --strip-components=1 \
    && go build -mod=readonly -trimpath -tags netgo \
        -ldflags "-w -X main.version=v2.3.0 -X main.revision=$EXPORTARR_REVISION" \
        -o /exportarr ./cmd/exportarr

FROM gcr.io/distroless/static:nonroot@sha256:8ce6dd87e9823c5b48dcfb2c8604714ccb351ce59607327bcc4957448da279b5

ENV PORT=9707
COPY --from=build --chown=65532:65532 /exportarr /exportarr
COPY --from=build --chown=65532:65532 /sbin/tini-static /tini
COPY licenses/ /usr/share/licenses/dockerfiles/

LABEL org.opencontainers.image.authors="zekihan@noqer.com" \
    org.opencontainers.image.url="https://noqer.com/" \
    org.opencontainers.image.documentation="https://github.com/zekihan/dockerfiles/tree/main/exportarr" \
    org.opencontainers.image.source="https://github.com/zekihan/dockerfiles" \
    org.opencontainers.image.vendor="Zekihan AZMAN" \
    org.opencontainers.image.licenses="MIT" \
    org.opencontainers.image.title="exportarr" \
    org.opencontainers.image.description="Exportarr v2.3.0 built with the supported Go toolchain."

ENTRYPOINT ["/tini", "--", "/exportarr"]
