# semaphore

`ghcr.io/zekihan/semaphore` is the upstream `docker.io/semaphoreui/semaphore` image, pinned
by digest, without Terraform, OpenTofu and Terragrunt. Those binaries carried every fixable
critical vulnerability in v2.20.26, and the homelab runs only Ansible templates. Templates
of the removed types fail. The server and Ansible are unchanged. Linux AMD64 only.

The binaries stay in the inherited layers, so the download is not smaller.

## Validation

```sh
docker buildx build --platform linux/amd64 --load -t local/semaphore semaphore
bash semaphore/smoke-test.sh local/semaphore
```

The test runs without a network. It starts the server on a temporary SQLite database, logs
in, and runs Ansible against localhost.
