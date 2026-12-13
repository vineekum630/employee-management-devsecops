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

## Repository status

Phase 2 is in progress. This repository contains only its initial documentation
and Git ignore rules; the application and infrastructure files will be added
only in their respective phases.
