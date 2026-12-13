# Employee Management DevSecOps

A local-first learning project for building an Employee Management application and
its delivery platform. The application uses FastAPI, PostgreSQL, and a
browser-based HTML/CSS/JavaScript frontend. The delivery path will include
Jenkins, security scanning, Kind, Argo CD, Prometheus, and Grafana.

Implementation proceeds in validated phases; cloud infrastructure and paid
services are out of scope.

## Local environment

The project is designed for local Docker Desktop and Kind; it does not require
cloud infrastructure. Resource needs vary by phase. Start only the services
needed for the current exercise and stop them between phases rather than
running Jenkins, SonarQube, Kubernetes, Argo CD, Prometheus, and Grafana all
at once.

## Planned implementation

1. **System prerequisites** — inventory and prepare local tools. Complete;
   local Docker, Python, Git, and VS Code commands were verified.
2. **VS Code, GitHub, and repository** — establish this local repository and
   connect it to a private GitHub repository. Complete.
3. **Application** — implement the FastAPI employee API, PostgreSQL integration,
   and static frontend. Complete.
4. **Tests** — add focused Pytest coverage and run it locally. Complete;
   six tests pass.
5. **Containers** — create secure Docker images and a Docker Compose setup.
   Complete and smoke-tested.
6. **Local automation** — Terraform manages one local Docker bridge network;
   Ansible validates the local toolchain and project setup. Complete; no cloud
   infrastructure is provisioned.
7. **Jenkins setup** — run Jenkins locally. Complete; the controller setup
   wizard has been completed.
8. **CI/CD pipeline** — configure a separate Python agent and implement a
   declarative checkout-and-test pipeline. Complete; the first Jenkins build
   passed all six tests.
9. **Quality and security** — integrate SonarQube, OWASP Dependency-Check, and
   Trivy filesystem/image scans. Dependency-Check and Trivy filesystem checks
   are verified in Jenkins; SonarQube and image scanning are deferred for the
   resource and builder constraints described below.
10. **Kubernetes** — create a local Kind cluster and deploy the application.
    Complete; the API and PostgreSQL are healthy in the single-node cluster.
11. **Helm** — package and manage the Kubernetes deployment.
12. **GitOps** — deploy through Argo CD from version-controlled configuration.
13. **Observability** — collect metrics with Prometheus and visualize them in
    Grafana.
14. **End-to-end validation** — test the delivery flow and document findings.
15. **Final documentation and demo** — complete architecture, troubleshooting,
    and demonstration materials.

## Security principles

- Never commit credentials, tokens, private keys, or populated environment files.
- Use examples such as `.env.example` for variable names without secret values.
- Store CI credentials in Jenkins Credentials Manager and limit permissions.
- Prefer non-root containers, Kubernetes probes, and resource requests/limits.
- Explain scan findings and remediations; do not silently bypass security gates.

## Run locally

The native API process reads `DATABASE_URL` from a local `.env` file. On first
setup, copy both example files, use the same locally generated password in
each, then restrict their permissions. Never commit either populated file.

```sh
cp .env.example .env
cp .env.postgres.example .env.postgres
chmod 600 .env .env.postgres
docker volume create employee-management-postgres-data
terraform -chdir=terraform init
terraform -chdir=terraform plan
terraform -chdir=terraform apply
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r backend/requirements-dev.txt
docker compose --env-file .env.postgres -f docker/compose.yaml up -d db
cd backend
alembic upgrade head
uvicorn app.main:app --reload
```

Open the repository folder itself in VS Code (`code .`) to use its project
`.venv` interpreter setting. Run the tests from the repository root with
`pytest`; they use isolated in-memory SQLite and do not need PostgreSQL running.

```sh
pytest
```

The API and frontend are served from `http://127.0.0.1:8000`; interactive API
documentation is at `/docs`. PostgreSQL must be running before applying the
migration or using database-backed endpoints. The native API URL should point
to `localhost`; the Compose API uses the `db` service hostname.

## Run with Docker Compose

For a clean checkout, copy `.env.postgres.example` to `.env.postgres`, replace
the placeholder with a random local password, and restrict the file to your
user (`chmod 600 .env.postgres`). Create the persistent volume once with
`docker volume create employee-management-postgres-data`. Then run:

```sh
docker compose --env-file .env.postgres -f docker/compose.yaml up --build
```

Compose starts PostgreSQL, waits for its health check, applies Alembic
migrations, then starts the non-root API container. Both services have memory
and CPU limits; host ports bind to localhost. Stop the stack with
`docker compose --env-file .env.postgres -f docker/compose.yaml down`. This
preserves the named database volume; do not add `--volumes` unless you intend
to erase the local database.

The Kind deployment also uses localhost port 8000. Do not run the Compose API
and Kind API at the same time. To switch temporarily to Compose, scale the Kind
API to zero first; restore it after stopping Compose:

```sh
kubectl scale deployment/employee-management-api \
  --namespace employee-management --replicas=0
# Start or stop the Compose stack using the commands above.
kubectl scale deployment/employee-management-api \
  --namespace employee-management --replicas=1
```

## Phase 6: Terraform and Ansible locally

Terraform creates the `employee-management-local` bridge network in Docker
Desktop. Compose attaches the API and database to that externally managed
network; it still manages the application containers, and Terraform does not
manage the PostgreSQL data volume. This is local Docker resource management,
not cloud infrastructure provisioning.

The Terraform Docker provider talks to Docker Desktop through its local API
socket, which grants high-privilege control over local containers and
resources. Run only the reviewed project configuration. The network has
`prevent_destroy` enabled to guard against accidental removal.

Ansible's `site.yml` is a repeatable local preflight: it checks Terraform,
Docker Engine and Compose, verifies that both ignored environment files exist
with mode `0600` without reading or printing their contents, validates the
Compose file quietly, confirms the Terraform-managed network exists, and
creates the ignored `reports/tmp` directory for later scan output.

After creating the local environment files described above, initialize and
apply Terraform, then run the Ansible preflight:

```sh
export PATH="$HOME/.local/bin:$PATH"
terraform -chdir=terraform init
terraform -chdir=terraform validate
terraform -chdir=terraform plan
terraform -chdir=terraform apply
~/.venvs/employee-management-ansible/bin/ansible-playbook \
  -i ansible/inventory.ini ansible/site.yml
```

`terraform plan` shows the proposed resource changes before applying them.
Terraform state and provider files stay local and are excluded from Git. The
database volume remains outside Terraform state so Terraform cannot delete
database contents.

## Phase 7: Jenkins locally

Jenkins runs in its official LTS image with Java 21, pinned to a multi-architecture
image digest. Docker Compose limits it to 1.5 GiB and 1.5 CPUs, stores Jenkins
configuration in a named volume, and binds the web UI only to localhost. The
controller does not receive the Docker socket. Phase 8 uses a separate Python
build agent that also has no Docker socket.

Start Jenkins and check that its login page responds:

```sh
docker compose -f jenkins/compose.yaml config --quiet
docker compose -f jenkins/compose.yaml up -d
curl --fail --silent --show-error --output /dev/null \
  --write-out 'HTTP %{http_code}\n' http://127.0.0.1:8080/login
```

For the first setup, retrieve the one-time unlock key directly in your local
terminal and enter it in the browser at `http://127.0.0.1:8080`. Do not paste it
into chat or commit it:

```sh
docker exec employee-management-jenkins \
  cat /var/jenkins_home/secrets/initialAdminPassword
```

Choose **Install suggested plugins**, then create your own administrator
account in the setup wizard. Jenkins stores its configuration and credentials
in the local `employee-management-jenkins-home` Docker volume. Stopping Jenkins
with `docker compose -f jenkins/compose.yaml down` preserves that volume; do
not add `--volumes` unless you intend to erase Jenkins configuration.

## Phase 8: Jenkins agent and test pipeline

The Python build agent uses the official inbound-agent image with Python and
Git installed. It connects to the Jenkins controller over WebSocket on the
private Compose network and has no Docker socket or published ports. The
Declarative [Jenkinsfile](./Jenkinsfile) checks out the configured SCM,
installs the backend development requirements, runs Pytest, publishes JUnit
results, and cleans the workspace.

Create a permanent inbound node in Jenkins with:

- **Node name:** `python-agent-runner`
- **Remote root directory:** `/home/jenkins/agent`
- **Labels:** `python`
- **Usage:** only build jobs with matching labels
- **Launch method:** inbound agent / connect agent to controller (WebSocket)

Copy only the token value after `-secret` from the node launch command into the
local env file; do not copy the whole command, paste the token into chat, or
commit it. The file is ignored by Git and should remain private:

```sh
cp .env.jenkins-agent.example .env.jenkins-agent
chmod 600 .env.jenkins-agent
```

Edit `.env.jenkins-agent` locally and replace the placeholder with the secret
shown by Jenkins for `python-agent-runner`. The secret is passed to the agent
container as an environment variable, so Docker administrators on this
machine can inspect it. Do not use this pattern for an untrusted, shared host.
Then build and start the agent:

```sh
docker compose --env-file .env.jenkins-agent \
  -f jenkins/compose.yaml --profile agent up --build -d python-agent
docker compose --env-file .env.jenkins-agent \
  -f jenkins/compose.yaml --profile agent ps
```

For the private GitHub repository, add a Jenkins **Username with password**
credential using a fine-grained GitHub token restricted to this repository
with **Contents: read-only**. Set its credential ID to `github-readonly`; do
not put the token in the Jenkinsfile. Create a Pipeline job named
`employee-management-ci` using **Pipeline script from SCM**, select Git,
configure the repository URL, credential ID, `*/main`, and `Jenkinsfile`.
The job polls SCM every five minutes. Since Jenkins is bound to localhost, do
not expose it publicly just to receive GitHub webhooks.

The first Jenkins build completed successfully: checkout from `main` worked
and all six Pytest tests passed. Docker image building remains deferred: even
a separate agent with the Docker socket can control the host Docker daemon.
We will revisit a builder design before adding that capability.

The initial Phase 8 pipeline covered checkout and tests; Phase 9 adds these
security checks.

## Phase 9: quality and filesystem security scans

The Python agent image installs pinned OWASP Dependency-Check 13.1.0 and
Trivy 0.77.0 releases, verifying their SHA-256 checksums during the image
build. Jenkins stages only installed `METADATA` and `PKG-INFO` files for
Dependency-Check's experimental Python analyzer, rather than scanning Python
source files. It fails on CVSS scores of 7.0 or higher and rejects an empty
dependency report. Trivy scans the workspace for vulnerabilities and
misconfigurations and fails on HIGH or CRITICAL findings. Both scanners run so
their reports can be reviewed even if one gate fails; reports are archived
with the Jenkins build. Named Docker volumes retain the vulnerability database
caches between builds. Dependency-Check uses a free NVD API key stored in
Jenkins as a **Secret text** credential with ID `nvd-api-key`; the key is
passed only to the scanner and is never stored in the repository. To obtain a
key, request one at <https://nvd.nist.gov/developers/request-an-api-key>, then
add it under **Manage Jenkins → Credentials → System → Global credentials
(unrestricted) → Add Credentials**. Do not paste the key into chat or commit it.

The first anonymous update was stopped after repeated NVD request retries; the
first key-backed run (#5) used an invalid credential and failed the NVD update.
After correcting it, build #6 downloaded the NVD feed and passed all six tests,
but its Dependency-Check report was empty. Build #7 confirmed that the Python
analyzer also needs `--enableExperimental`. Build #8 then reported 202 package
records and 13 CVE matches (2 HIGH, 9 MEDIUM, 2 LOW), causing the configured
HIGH gate to fail. Report evidence showed ecosystem-identification false
positives: SQLAlchemy's MySQL dialect source was identified as a MySQL package,
`psycopg-binary` source was identified as version `0.0.0.0`, and a Python
OpenTelemetry distribution was matched to a Node.js CVE. The latter is
suppressed only for that exact package/CVE in
`security/dependency-check-suppressions.xml`; the first two source-based
matches are avoided by scanning installed package metadata only. The next
Jenkins run (#9) verified the narrower input: all six tests passed,
Dependency-Check analyzed 38 package metadata records with no unsuppressed
findings, and the report retained one explicitly documented suppression.

Build #9's Trivy report had no findings in the scanned Dockerfiles and
Terraform configuration. It did not report Python package vulnerabilities, so
that is not evidence that application dependencies are vulnerability-free.
SonarQube Community Build is deferred: Docker Desktop is limited to 3.82 GiB,
while the official small-scale starting requirement is 4 GB, and the Docker VM
currently has `vm.max_map_count=262144` instead of the required 524288. Raising
the VM kernel setting or Docker memory allocation needs a separate resource
review and approval.

Trivy image scanning remains deferred with Docker image building. The Jenkins
agent intentionally has no Docker socket; a separate, safer image-builder
design is needed before adding either capability.

## Phase 10: local Kind Kubernetes deployment

Kind v0.33.0 and kubectl v1.37.4 are installed under `~/.local/bin` from their
official releases and verified against published SHA-256 checksums. Add that
directory to the shell path before using them:

```sh
export PATH="$HOME/.local/bin:$PATH"
```

The `employee-management` cluster has one control-plane node running
Kubernetes v1.37.0. `kubernetes/kind-config.yaml` maps host
`127.0.0.1:8000` to NodePort 30080, keeping the application reachable only from
this computer. The manifests create an `employee-management` namespace, a
PostgreSQL Deployment with a 1 GiB persistent volume, and the API Deployment.
The API runs as UID 100, has CPU/memory requests and limits, applies Alembic
migrations at startup, and uses `/health` and `/health/live` for readiness and
liveness checks. PostgreSQL is exposed only inside the cluster.

Build and load the local images, then create the namespace, Secrets, and
workloads:

```sh
docker compose --env-file .env.postgres -f docker/compose.yaml build app
docker compose --env-file .env.postgres -f docker/compose.yaml pull db
kind create cluster --name employee-management \
  --config kubernetes/kind-config.yaml
./kubernetes/load-images.sh
kubectl apply -f kubernetes/namespace.yaml
./kubernetes/create-secrets.sh
kubectl apply -f kubernetes/postgres.yaml
kubectl rollout status deployment/postgres \
  --namespace employee-management
kubectl apply -f kubernetes/app.yaml
kubectl rollout status deployment/employee-management-api \
  --namespace employee-management
```

`load-images.sh` imports the app image and saves the PostgreSQL image for the
host architecture before loading it. This avoids the multi-platform archive
import error encountered with Docker Engine 29. `create-secrets.sh` reads the
ignored, mode-600 `.env.postgres` file and creates separate PostgreSQL and API
Secrets; the API connection URL is percent-encoded in a private temporary file
that the script removes. Secret values are never printed or committed.
Kubernetes Secrets are base64-encoded in the local cluster and are not
encrypted at rest by default, so this setup is for the local learning
environment only.

The Kubernetes PostgreSQL instance uses its own PVC and starts empty; the
stopped Compose database volume is preserved but is not copied into Kind. The
API is available at `http://127.0.0.1:8000`, its docs at `/docs`, and its
database-backed readiness check at `/health`. Validation passed: both
Deployments reached Ready, the PVC bound, `/health` returned `ready`,
`/health/live` returned `alive`, and `GET /api/v1/employees` returned `[]`.
Jenkins and its Python agent were restarted after cluster creation. The
Compose API and database containers remain stopped to avoid the port conflict;
their database volume is untouched.

The first Jenkins run after deployment (Build #11) caught five HIGH Kubernetes
misconfigurations: missing read-only root filesystems and explicit security
contexts. These were fixed in commit `9b7b9ac` by hardening the API and
PostgreSQL workload security contexts. Jenkins Build #12 passed on that commit:
all six tests passed, Dependency-Check analyzed 38 installed package records,
and the Trivy report contained zero vulnerabilities and zero misconfiguration
failures across the scanned Dockerfiles, Kubernetes manifests, and Terraform.

## Repository status

Phases 1–10 are complete. The FastAPI CRUD API, PostgreSQL model and Alembic
migration, health routes, request logging, static frontend, focused Pytest
coverage, non-root Docker image, resource-limited Compose stack, local
Terraform network, Ansible preflight, and local Kind deployment are implemented
and validated. The `employee-management-ci` pipeline passed Build #12 with all
six tests, Dependency-Check, and Trivy filesystem scanning. SonarQube and Docker
image scanning remain deferred as described above. Next is Phase 11: package
the application deployment with Helm.
