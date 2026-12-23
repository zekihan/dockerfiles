#!/usr/bin/env bash
set -euo pipefail
image=${1:?Usage: smoke-test.sh IMAGE}
container=$(docker run -d -p 127.0.0.1::9707 "$image" sonarr \
    --url http://127.0.0.1:9 --api-key smoketest000000000000000000)
trap 'docker rm -f "$container" >/dev/null' EXIT
url="http://$(docker port "$container" 9707/tcp)"
curl --silent --show-error --fail --max-time 5 --retry 15 --retry-connrefused --retry-delay 1 "$url/healthz" >/dev/null
