# Security Architecture

## 1. Authentication & Authorization
- **Passwords**: Salted PBKDF2/Argon2/bcrypt hashing (`passlib` / `hashlib` PBKDF2-HMAC-SHA256 fallback).
- **Tokens**: Short-lived JWT access tokens (`30m`) + rotatable refresh tokens (`7d`) with token type claims (`access` vs `refresh`).
- **RBAC**: Roles (`viewer`, `researcher`, `analyst`, `admin`) enforced at FastAPI dependency boundaries and reflected in agent tool permission policies.

## 2. Secrets, Logging & Input Safety
- Secrets loaded strictly from environment variables; never logged or serialized in API responses or ZIP archives.
- Structured JSON logging with correlation IDs (`X-Request-ID`) and automatic secret masking (`api_key`, `password`, `token`, `secret`).
- Sliding-window rate limiting per IP/user via Redis or in-memory store.

## 3. Trading Safety & Regulatory Guardrails
- `LIVE_TRADING_ENABLED=false` hard default.
- Research outputs carry explicit SEBI-aware educational/research classification metadata and disclaimers without claiming automated regulatory compliance.
- Comprehensive `AuditLog` entries for auth events, report generation, paper orders, risk overrides, and admin actions.
