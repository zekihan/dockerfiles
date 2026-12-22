# semaphore third-party notices

This image extends the upstream Semaphore UI image `docker.io/semaphoreui/semaphore`,
pinned by digest in the Dockerfile, and removes its Terraform, OpenTofu and Terragrunt
binaries from the final filesystem. They remain in the inherited upstream layers under
their own licenses. Semaphore UI is distributed under the MIT License, included as
`semaphore-LICENSE`. Source: https://github.com/semaphoreui/semaphore. Alpine packages
and Python dependencies in the upstream image retain their own licenses.

The Dockerfile and scripts that build this image are original to the dockerfiles
source repository and licensed under AGPL-3.0-only (`AGPL-3.0-only.txt`).

The image is independently packaged and is not an official Semaphore UI image.
