# paperless-ngx third-party notices

This image extends the unmodified upstream Paperless-ngx image
`ghcr.io/paperless-ngx/paperless-ngx`, pinned by digest in the Dockerfile.
Paperless-ngx is distributed under the GNU General Public License v3.0, included
as `paperless-ngx-LICENSE`. Source: https://github.com/paperless-ngx/paperless-ngx.
Debian packages and Python dependencies in the upstream image retain their own
licenses.

`/usr/share/tesseract-ocr/5/tessdata/tur.traineddata` is the Turkish model from
tesseract-ocr/tessdata_fast 4.1.0, distributed under the Apache License 2.0
(`tessdata_fast-LICENSE`). Source:
https://github.com/tesseract-ocr/tessdata_fast/tree/4.1.0.

The Dockerfile and scripts that build this image are original to the dockerfiles
source repository and licensed under AGPL-3.0-only (`AGPL-3.0-only.txt`).

The image is independently packaged and is not an official Paperless-ngx image.
