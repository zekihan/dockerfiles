#!/usr/bin/env bash
# Smoke-test a prepared Semaphore image without network or extra privileges.
set -euo pipefail

image=${1:?usage: smoke-test.sh IMAGE}
name=semaphore-smoke-$$
trap 'docker rm -f "$name" >/dev/null 2>&1 || true' EXIT

docker run -d --name "$name" --network none --cap-drop ALL --security-opt no-new-privileges \
  --tmpfs /etc/semaphore:uid=1001 --tmpfs /var/lib/semaphore:uid=1001 \
  -e SEMAPHORE_DB_DIALECT=sqlite -e SEMAPHORE_ADMIN=smoke -e SEMAPHORE_ADMIN_PASSWORD=smoke-test \
  -e SEMAPHORE_ACCESS_KEY_ENCRYPTION=AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA= \
  "$image" >/dev/null

for _ in $(seq 1 30); do
  docker exec "$name" curl -fsS http://127.0.0.1:3000/api/ping >/dev/null 2>&1 && break
  sleep 1
done

docker exec "$name" sh -c '
  set -eu
  test "$(id -u)" = 1001
  test "$(curl -fsS http://127.0.0.1:3000/api/ping)" = pong
  curl -fsS -H "content-type: application/json" -d "{\"auth\":\"smoke\",\"password\":\"smoke-test\"}" \
    http://127.0.0.1:3000/api/auth/login
  ansible localhost -m ping | grep -q pong
  ansible-galaxy collection list 2>/dev/null | grep -q "^community.general "
  for tool in terraform tofu terragrunt; do
    if command -v "$tool"; then echo "$tool is still present" >&2; exit 1; fi
  done
  test -s /usr/share/licenses/dockerfiles/NOTICE.md
' || { docker logs "$name" 2>&1 | tail -30 >&2; exit 1; }
