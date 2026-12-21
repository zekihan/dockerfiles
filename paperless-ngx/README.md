# paperless-ngx

`ghcr.io/zekihan/paperless-ngx` is the upstream
`ghcr.io/paperless-ngx/paperless-ngx` image, pinned by digest, plus the Turkish
Tesseract model. Nothing from upstream is changed: the final stage only adds
files. It is built for Linux AMD64 and ARM64. `version` follows the
Paperless-ngx release, and Renovate tracks it together with the `FROM` pin.

Upstream installs extra OCR languages from `PAPERLESS_OCR_LANGUAGES` with
`apt-get` on every start, which needs root and several capabilities. With the
model baked in, the homelab deployment leaves that variable unset and runs the
container as its `paperless` user (UID 1000) with every capability dropped,
under the Kubernetes `restricted` Pod Security level. `PAPERLESS_OCR_LANGUAGE`
still selects `tur+eng` for OCR.

## Added files

| Path | Purpose |
| --- | --- |
| `/usr/share/tesseract-ocr/5/tessdata/tur.traineddata` | tessdata_fast 4.1.0 Turkish model, checksum-pinned; the same file as Debian's `tesseract-ocr-tur` |
| `/usr/share/licenses/dockerfiles/` | notices |

## Validation

```sh
docker buildx build --platform linux/amd64 --load -t local/paperless-ngx paperless-ngx
bash paperless-ngx/smoke-test.sh local/paperless-ngx
```
