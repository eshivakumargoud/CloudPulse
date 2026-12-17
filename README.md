# CloudPulse
Portfolio-scale service health monitoring with FastAPI, periodic HTTP probes, Prometheus metrics, alert rules, Grafana dashboards and pytest regression tests.

## Run
Docker Desktop: `docker compose up --build`. Dashboard http://localhost:8002, API docs /docs, Prometheus http://localhost:9090, Grafana http://localhost:3002 (default local demo admin/admin; change on login). Open the provisioned CloudPulse dashboard. Stop with `docker compose down`.

Without Docker: Python 3.12, `python -m pip install -r requirements.txt`, `python -m uvicorn app:app --port 8000`. Open http://localhost:8000. The built-in demo health endpoint is monitored every five seconds. Set DEMO_URL to a trusted service URL before starting to monitor another endpoint. No arbitrary URL submission is exposed.

## Tests
`python -m pytest -q` checks health endpoint, dashboard, metrics, successful and unsuccessful probes, and connection failure. GitHub Actions runs tests. Prometheus alert rules flag unhealthy targets and monitor downtime; external notification delivery is not configured. Grafana and Docker integration are not verified in the generation environment.

## Scope
Single process, latest status in memory, no authentication, no persistent application history (Prometheus retains metrics while running). Local demo only. Production requires authentication, TLS, durable volumes, secret management, alert routing and load testing.

## Publish
Create an empty CloudPulse repository. Run `git init`, `git add .`, `git commit -m "Initial CloudPulse prototype"`, `git branch -M main`, `git remote add origin https://github.com/YOUR_USERNAME/CloudPulse.git`, `git push -u origin main`.
