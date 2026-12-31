#!/usr/bin/env bash
set -euo pipefail
image=${1:?Usage: smoke-test.sh IMAGE}
docker run --rm --network none --entrypoint /sbin/apk "$image" info --installed 'brotli-libs>=1.2.1-r0'
container=$(docker run -d -p 127.0.0.1::8989 "$image")
trap 'docker rm -f "$container" >/dev/null' EXIT
url="http://$(docker port "$container" 8989/tcp)"
curl --silent --show-error --fail --max-time 5 --retry 30 --retry-all-errors --retry-delay 1 "$url/ping" >/dev/null
