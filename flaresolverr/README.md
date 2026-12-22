# flaresolverr

`ghcr.io/zekihan/flaresolverr` runs the unchanged Python code of an upstream FlareSolverr
release on Debian 13 with a current Chromium. Upstream releases about twice a year, so its
image ships a browser with known holes for months. Linux AMD64 only.

## What differs from upstream

- Debian 13 instead of 12, with all package updates at build time.
- `CHROMIUM_VERSION` is pinned, and Renovate bumps it from Debian's security archive. Each
  bump changes the build inputs, so the nightly workflow rebuilds and tests the image.
  Debian drops old versions, so rebuilding with an outdated pin fails.
- A newer `certifi`, and no `selenium-manager`: FlareSolverr passes its own driver.
- The driver is copied out of its Debian path, because FlareSolverr patches it at startup
  and runs as UID 1000.

When upstream changes its Dockerfile, compare it with this one.

## Validation

```sh
docker buildx build --platform linux/amd64 --load -t local/flaresolverr flaresolverr
bash flaresolverr/smoke-test.sh local/flaresolverr
```

The test runs without a network. It loads a page, reuses a session and sends a POST, which
catches a Chromium that the driver patching cannot handle. It cannot tell whether
Cloudflare still accepts the browser; try a protected page by hand after a big jump.
