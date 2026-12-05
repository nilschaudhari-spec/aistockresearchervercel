# Known Issues & Environment Limitations

| ID | Severity | Component | Description | Mitigation / Status |
|---|---|---|---|---|
| KI-001 | Medium | Infrastructure | Docker CLI is not installed on the build host, so live `docker compose up` container runtime tests cannot run on this machine. | Author complete `docker-compose*.yml`, `Dockerfile`, and `nginx` configs; validate syntax and run backend/frontend directly against local Python/Node and SQLite/in-memory Redis fallback in tests. |
| KI-002 | Info | External Integrations | Live NSE/BSE/MCX data feeds, broker APIs, news feeds, and commercial LLM API keys are unconfigured in the workspace environment. | All adapters implement strict configuration validation, health reporting (`unconfigured`), error handling, and unit/integration tests using realistic fixture datasets without faking live connectivity. |
