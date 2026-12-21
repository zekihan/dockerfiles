#!/usr/bin/env bash
# Smoke-test a prepared paperless-ngx image without network or credentials.
set -euo pipefail

image=${1:?usage: smoke-test.sh IMAGE}

docker run --rm --user 1000:1000 --cap-drop ALL --entrypoint sh "$image" -c '
  set -eu
  test "$(id -un)" = paperless
  echo "7393381111e1152420fc4092cb44eef4237580d21b92bf30d7d221aad192c6b7  /usr/share/tesseract-ocr/5/tessdata/tur.traineddata" | sha256sum -c -
  tesseract --list-langs 2>/dev/null | grep -qx tur
  tesseract --list-langs 2>/dev/null | grep -qx eng
  test -s /usr/share/licenses/dockerfiles/NOTICE.md
'
