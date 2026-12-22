FROM docker.io/semaphoreui/semaphore:v2.20.26@sha256:354676eb4ccf7e0cf136a68bbe59d1bce1dce63d286af84cb212177eecb6e33e AS final

# Only Ansible templates run here. These bundled binaries lag behind their own security
# fixes; rm without -f fails the build if upstream moves them.
USER root
RUN rm /usr/local/bin/terraform /usr/local/bin/tofu /usr/local/bin/terragrunt
USER 1001
COPY licenses/ /usr/share/licenses/dockerfiles/

LABEL org.opencontainers.image.authors="zekihan@noqer.com" \
    org.opencontainers.image.url="https://noqer.com/" \
    org.opencontainers.image.documentation="https://github.com/zekihan/dockerfiles/tree/main/semaphore" \
    org.opencontainers.image.source="https://github.com/zekihan/dockerfiles" \
    org.opencontainers.image.vendor="Zekihan AZMAN" \
    org.opencontainers.image.licenses="MIT AND AGPL-3.0-only" \
    org.opencontainers.image.title="semaphore" \
    org.opencontainers.image.description="Upstream Semaphore UI for Ansible only, without Terraform, OpenTofu and Terragrunt."
