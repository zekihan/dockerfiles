#!/usr/bin/env bash
set -euo pipefail
image=${1:?Usage: smoke-test.sh IMAGE}
docker run --rm --entrypoint /bin/sh "$image" -ec '
    info=$(apk info -v glib)
    version=$(printf "%s\n" "$info" | sed -n "s/^glib-//p")
    test -n "$version"
    comparison=$(apk version --test "$version" 2.88.4-r1)
    test "$comparison" = "=" || test "$comparison" = ">"
'
container=$(docker run -d -p 127.0.0.1::6767 "$image")
trap 'docker rm -f "$container" >/dev/null' EXIT
url="http://$(docker port "$container" 6767/tcp)"
curl --silent --show-error --fail --max-time 5 --retry 30 --retry-all-errors --retry-delay 1 "$url/" >/dev/null
