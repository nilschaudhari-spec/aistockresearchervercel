# Admin Manual

- **Overview & Safety**: `/admin` displays user/instrument/report/workflow counts, provider health, and `live_trading_enabled: false` verification.
- **Audit Logs**: Query `GET /api/v1/admin/audit-logs` for registration, login, research workflow, and paper-order events.
- **Role Management**: Admins can update user roles (`viewer`, `researcher`, `analyst`, `admin`) via `PATCH /api/v1/users/{id}/role`.
