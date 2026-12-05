# Production Deployment

1. Copy `.env.example` to `.env` with strong `SECRET_KEY`, PostgreSQL credentials, and Redis URLs.
2. Ensure `LIVE_TRADING_ENABLED=false` unless intentionally deploying an audited execution service.
3. Place TLS certificates in `infrastructure/nginx/certs/` and configure HTTPS server block in `infrastructure/nginx/nginx.conf`.
4. Launch stack: `docker compose -f docker-compose.prod.yml up -d --build`.
5. Run Alembic migrations: `docker compose -f docker-compose.prod.yml exec backend alembic upgrade head`.
