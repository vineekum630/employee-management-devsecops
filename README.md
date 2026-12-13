# Employee Management DevSecOps

A local-first learning project for building an Employee Management application and
its delivery platform. The application will use FastAPI, PostgreSQL, and a
browser-based HTML/CSS/JavaScript frontend. The delivery path will include
Jenkins, security scanning, Kind, Argo CD, Prometheus, and Grafana.

No application code has been added yet. Implementation proceeds in validated
phases; cloud infrastructure and paid services are out of scope.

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
   connect it to a private GitHub repository.
3. **Application** — implement the FastAPI employee API, PostgreSQL integration,
   and static frontend.
4. **Tests** — add focused Pytest coverage and run it locally.
5. **Containers** — create secure Docker images and a Docker Compose setup.
6. **Local automation** — use Terraform only for suitable local resources and
   Ansible for repeatable host/project setup.
7. **Jenkins setup** — run Jenkins locally and configure its agent.
8. **CI/CD pipeline** — implement and explain a declarative Jenkins pipeline.
9. **Quality and security** — integrate SonarQube, OWASP Dependency-Check, and
   Trivy filesystem/image scans.
10. **Kubernetes** — create a local Kind cluster and deploy the application.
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

## Repository status

Phases 3, 4, and 5 are complete. The FastAPI CRUD API, PostgreSQL model and
Alembic migration, health routes, request logging, static frontend, focused
Pytest coverage, non-root Docker image, and resource-limited Compose stack are
implemented. All six tests pass; native PostgreSQL and containerized CRUD
smoke checks passed. Terraform and Ansible local automation are next.
