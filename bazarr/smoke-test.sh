#!/usr/bin/env bash
set -euo pipefail
image=${1:?Usage: smoke-test.sh IMAGE}
docker run --rm --entrypoint /bin/sh "$image" -ec \
    'test "$(apk version --test "$(apk info -v glib | sed -n "s/^glib-//p")" 2.88.4-r1)" != "<"'
container=$(docker run -d -p 127.0.0.1::6767 "$image")
trap 'docker rm -f "$container" >/dev/null' EXIT
url="http://$(docker port "$container" 6767/tcp)"
curl --silent --show-error --fail --max-time 5 --retry 30 --retry-all-errors --retry-delay 1 "$url/" >/dev/null
