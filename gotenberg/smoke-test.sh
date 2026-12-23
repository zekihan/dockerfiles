#!/usr/bin/env bash
set -euo pipefail
image=${1:?Usage: smoke-test.sh IMAGE}
work=$(mktemp -d)
container=
cleanup() {
    if [[ -n "$container" ]]; then
        docker rm -f "$container" >/dev/null
    fi
    rm -rf "$work"
}
trap cleanup EXIT
printf '<!doctype html><title>Smoke test</title><p>Gotenberg Chromium</p>\n' > "$work/index.html"
container=$(docker run -d -p 127.0.0.1::3000 "$image")
url="http://$(docker port "$container" 3000/tcp)"
curl --silent --show-error --fail --retry 20 --retry-connrefused --retry-delay 1 "$url/health" >/dev/null
curl --silent --show-error --fail --max-time 30 \
    -F "files=@$work/index.html" "$url/forms/chromium/convert/html" -o "$work/test.pdf"
[[ "$(head -c 5 "$work/test.pdf")" == '%PDF-' ]]
