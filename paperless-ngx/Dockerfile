FROM ghcr.io/paperless-ngx/paperless-ngx:3.6.3@sha256:51992fd0d2b070a52c55b389025ee13d80991f05828f3c07b360e15d6a58b517 AS final

# The same file Debian's tesseract-ocr-tur 1:4.1.0-2 installs, so the container
# needs no apt-get at startup and can run as its non-root paperless user.
ADD --checksum=sha256:7393381111e1152420fc4092cb44eef4237580d21b92bf30d7d221aad192c6b7 --chmod=0644 \
    https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/tur.traineddata \
    /usr/share/tesseract-ocr/5/tessdata/tur.traineddata
COPY licenses/ /usr/share/licenses/dockerfiles/

LABEL org.opencontainers.image.authors="zekihan@noqer.com" \
    org.opencontainers.image.url="https://noqer.com/" \
    org.opencontainers.image.documentation="https://github.com/zekihan/dockerfiles/tree/main/paperless-ngx" \
    org.opencontainers.image.source="https://github.com/zekihan/dockerfiles" \
    org.opencontainers.image.vendor="Zekihan AZMAN" \
    org.opencontainers.image.licenses="GPL-3.0-only AND Apache-2.0" \
    org.opencontainers.image.title="paperless-ngx" \
    org.opencontainers.image.description="Upstream Paperless-ngx with the Turkish Tesseract language data baked in, so it starts without root or package installs."
