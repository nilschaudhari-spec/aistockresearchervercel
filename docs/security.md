# Security & Regulatory Compliance (`docs/security.md`, `docs/compliance.md`)

- PBKDF2-HMAC-SHA256 salted password hashing (310,000 iterations), HS256 JWT access tokens + rotated refresh tokens with revocation, RBAC (`viewer`, `researcher`, `analyst`, `admin`), sliding-window rate limiter, correlation IDs, secret masking in logs, and `AuditLog` persistence.
