# DevOps CI/CD Pipeline

A small, complete CI/CD project: a dependency-free Python web service that is
tested, containerised with Docker, published to GitHub Container Registry by
GitHub Actions, and served behind an Nginx reverse proxy with Docker Compose.

Built to demonstrate the everyday DevOps workflow — **code → test → build →
publish → run** — using AWS-style production patterns (health checks, reverse
proxying, immutable image tags) that transfer directly to EC2 or any Linux
server.

## Architecture

```mermaid
flowchart LR
    Dev[Developer pushes to main] --> GHA[GitHub Actions]
    GHA --> Test[Unit tests]
    Test --> Build[Docker build]
    Build --> GHCR[Push image to GHCR<br/>latest + commit SHA tags]
    GHCR --> Smoke[Smoke test /health]
    Smoke --> Server[Server pulls image]
    Server --> Nginx[Nginx reverse proxy :8080]
    Nginx --> App[Python app container :8000]
```

## What the pipeline does

On every push or pull request to `main` (`.github/workflows/ci-cd.yml`):

1. **Test** — checks out the code, sets up Python 3.12 and runs the unit
   tests in `tests/`.
2. **Build and push** (only on `main`, never on pull requests) — builds the
   Docker image and pushes it to GitHub Container Registry with two tags:
   `latest` and the exact commit SHA, so any deployment can be rolled back to
   a known image.
3. **Smoke test** — runs the pushed image and polls the `/health` endpoint
   until it responds, failing the pipeline if the container does not come up
   healthy.

Older in-progress runs for the same branch are cancelled automatically, so CI
minutes are not wasted on outdated commits.

## Run it locally

Requirements: Docker with the Compose plugin.

```bash
git clone https://github.com/vishal9519/devops-cicd-pipeline.git
cd devops-cicd-pipeline
docker compose up --build
```

Then:

```bash
curl http://localhost:8080/
curl http://localhost:8080/health
```

Expected health response:

```json
{"status": "healthy", "service": "devops-cicd-pipeline", "version": "1.0.0"}
```

Stop everything with `docker compose down`.

### Run without Docker

The app uses only the Python standard library:

```bash
python3 app.py            # listens on port 8000
python3 -m unittest discover -s tests -v
```

## Project structure

```
.
├── app.py                       # Dependency-free Python web service (/, /health)
├── tests/
│   └── test_app.py              # Unit tests run by the pipeline
├── Dockerfile                   # Non-root, health-checked Python image
├── docker-compose.yml           # App + Nginx reverse proxy
├── nginx/
│   └── nginx.conf               # Reverse-proxy configuration
└── .github/
    └── workflows/
        └── ci-cd.yml            # Test → build → push → smoke-test pipeline
```

## Design choices

- **No third-party dependencies** — the image is small, builds fast and has
  almost no supply-chain surface.
- **Non-root container user** and a Docker `HEALTHCHECK` hitting `/health`.
- **Immutable image tags** — every build is tagged with its commit SHA as well
  as `latest`, making rollbacks a one-line change.
- **Nginx in front of the app**, mirroring how the same stack would run on an
  EC2 instance or Linux VPS, with the app port never exposed directly.
- **Pull requests are tested but never publish images**, so unreviewed code
  cannot reach the registry.

## Deploying to a server

On any Linux server with Docker installed:

```bash
docker pull ghcr.io/vishal9519/devops-cicd-pipeline:latest
docker run -d --restart unless-stopped -p 8000:8000 \
  ghcr.io/vishal9519/devops-cicd-pipeline:latest
curl http://localhost:8000/health
```

Put Nginx in front of port 8000 (see `nginx/nginx.conf`) and point your
domain at the server to serve it publicly.

## Tech stack

Python 3.12 · Docker · Docker Compose · Nginx · GitHub Actions · GitHub
Container Registry · Linux

## Author

**Vishal Chaurasiya** — AWS & DevOps Engineer
[LinkedIn](https://www.linkedin.com/in/vishal-chaurasiya-devops) ·
[GitHub](https://github.com/vishal9519)
