#!/usr/bin/env bash
# Smoke-test a prepared FlareSolverr image without network or extra privileges.
# Catches a Chromium update that the driver patching in FlareSolverr cannot handle.
set -euo pipefail

image=${1:?usage: smoke-test.sh IMAGE}
name=flaresolverr-smoke-$$
trap 'docker rm -f "$name" >/dev/null 2>&1 || true' EXIT

docker run -d --name "$name" --network none --user 1000:1000 --cap-drop ALL \
  --security-opt no-new-privileges --shm-size 256m \
  -e LOG_LEVEL=info -e HEADLESS=true -e TEST_URL=http://127.0.0.1:8000/ \
  --entrypoint /usr/bin/dumb-init "$image" -- sh -c '
    python3 -c "
import http.server
class Handler(http.server.BaseHTTPRequestHandler):
    def reply(self):
        size = int(self.headers.get(\"content-length\") or 0)
        body = f\"<html><title>smoke</title><p>{self.command} {self.rfile.read(size).decode()}</p></html>\".encode()
        self.send_response(200)
        self.send_header(\"content-type\", \"text/html\")
        self.send_header(\"set-cookie\", \"visited=yes\")
        self.end_headers()
        self.wfile.write(body)
    do_GET = do_POST = reply
http.server.ThreadingHTTPServer((\"127.0.0.1\", 8000), Handler).serve_forever()
" 2>/dev/null &
    exec /usr/local/bin/python -u /app/flaresolverr.py' >/dev/null

docker exec -i "$name" python3 - <<'PY' || { docker logs --tail 40 "$name" >&2; exit 1; }
import json
import time
import urllib.request

SITE = "http://127.0.0.1:8000/"


def call(**body):
    request = urllib.request.Request(
        "http://127.0.0.1:8191/v1",
        json.dumps({"maxTimeout": 60000, **body}).encode(),
        {"content-type": "application/json"},
    )
    answer = json.load(urllib.request.urlopen(request, timeout=90))
    assert answer["status"] == "ok", answer
    return answer


for _ in range(60):
    try:
        urllib.request.urlopen("http://127.0.0.1:8191/health", timeout=5)
        break
    except OSError:
        time.sleep(1)
else:
    raise SystemExit("FlareSolverr did not start")

page = call(cmd="request.get", url=SITE)["solution"]
assert "GET" in page["response"] and "HeadlessChrome" not in page["userAgent"], page
session = call(cmd="sessions.create")["session"]
for _ in range(2):
    page = call(cmd="request.get", url=SITE, session=session)["solution"]
assert any(cookie["name"] == "visited" for cookie in page["cookies"]), page["cookies"]
page = call(cmd="request.post", url=SITE, postData="a=b")["solution"]
assert "POST a=b" in page["response"], page["response"]
call(cmd="sessions.destroy", session=session)
print("ok:", page["userAgent"])
PY

docker exec "$name" test -s /usr/share/licenses/dockerfiles/NOTICE.md
