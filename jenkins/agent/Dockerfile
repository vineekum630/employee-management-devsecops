FROM jenkins/inbound-agent:latest-jdk21@sha256:7b2298c381fdecb6b197976079e5b7383b9a80a07830ac5be606e2e1fc9bb990

ARG TARGETARCH

ENV TRIVY_CACHE_DIR=/home/jenkins/.cache/trivy \
    DEPENDENCY_CHECK_DATA=/home/jenkins/.dependency-check-data

USER root

RUN apt-get update \
    && apt-get install --no-install-recommends --yes \
        ca-certificates \
        curl \
        git \
        python3 \
        python3-pip \
        python3-venv \
        unzip \
    && rm -rf /var/lib/apt/lists/*

RUN set -eu; \
    case "${TARGETARCH}" in \
      arm64) \
        trivy_arch="ARM64"; \
        trivy_sha256="fd74c0251b136a68532f1cdbe38c3a52c2da1b4f11b0b81f643babfbc36ca595" \
        ;; \
      amd64) \
        trivy_arch="64bit"; \
        trivy_sha256="c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6" \
        ;; \
      *) \
        echo "Unsupported build architecture: ${TARGETARCH}" >&2; \
        exit 1 \
        ;; \
    esac; \
    curl --fail --location --silent --show-error --retry 3 \
      "https://github.com/aquasecurity/trivy/releases/download/v0.77.0/trivy_0.77.0_Linux-${trivy_arch}.tar.gz" \
      --output /tmp/trivy.tar.gz; \
    printf '%s  %s\n' "${trivy_sha256}" /tmp/trivy.tar.gz | sha256sum --check; \
    tar -xzf /tmp/trivy.tar.gz -C /usr/local/bin trivy; \
    curl --fail --location --silent --show-error --retry 3 \
      "https://github.com/dependency-check/DependencyCheck/releases/download/v13.1.0/dependency-check-13.1.0-release.zip" \
      --output /tmp/dependency-check.zip; \
    printf '%s  %s\n' \
      "978733c2db2c55f60638deb2ea35f5dd05873e8417f408493f1e54aa7b4a525d" \
      /tmp/dependency-check.zip | sha256sum --check; \
    unzip -q /tmp/dependency-check.zip -d /opt; \
    test -x /opt/dependency-check/bin/dependency-check.sh; \
    ln -s /opt/dependency-check/bin/dependency-check.sh /usr/local/bin/dependency-check.sh; \
    mkdir -p /home/jenkins/.cache/trivy /home/jenkins/.dependency-check-data; \
    chown -R jenkins:jenkins /home/jenkins/.cache /home/jenkins/.dependency-check-data; \
    rm -f /tmp/trivy.tar.gz /tmp/dependency-check.zip

USER jenkins
