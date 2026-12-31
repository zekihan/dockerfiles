#!/usr/bin/env bash
set -euo pipefail
image=${1:?Usage: smoke-test.sh IMAGE}
docker run --rm --entrypoint /bin/sh "$image" -ec '
    info=$(apk info -v brotli-libs)
    version=$(printf "%s\n" "$info" | sed -n "s/^brotli-libs-//p")
    test -n "$version"
    comparison=$(apk version --test "$version" 1.2.1-r0)
    test "$comparison" = "=" || test "$comparison" = ">"
'
container=$(docker run -d -p 127.0.0.1::8989 "$image")
trap 'docker rm -f "$container" >/dev/null' EXIT
url="http://$(docker port "$container" 8989/tcp)"
curl --silent --show-error --fail --max-time 5 --retry 30 --retry-all-errors --retry-delay 1 "$url/ping" >/dev/null
