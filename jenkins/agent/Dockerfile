FROM jenkins/inbound-agent:latest-jdk21@sha256:7b2298c381fdecb6b197976079e5b7383b9a80a07830ac5be606e2e1fc9bb990

USER root

RUN apt-get update \
    && apt-get install --no-install-recommends --yes \
        git \
        python3 \
        python3-pip \
        python3-venv \
    && rm -rf /var/lib/apt/lists/*

USER jenkins
