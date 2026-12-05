# Database Architecture

- **ORM & Migrations**: SQLAlchemy 2.x async ORM (`app/models/*.py`) + Alembic (`backend/migrations/versions/0001_initial.py`).
- **Dialects**: PostgreSQL 16 + TimescaleDB in production (`docker-compose.prod.yml`); `sqlite+aiosqlite` supported for local/CI verification.
- **Core Tables**: `users`, `refresh_tokens`, `instruments`, `candles` (unique constraint `uq_candle_inst_tf_ts`), `market_snapshots`, `market_regimes`, `technical_signals`, `detected_patterns`, `saved_scan_profiles`, `news_articles` (unique `content_hash`), `fundamental_records`, `portfolios`, `portfolio_holdings`, `portfolio_transactions`, `watchlists`, `paper_accounts`, `paper_orders`, `paper_positions`, `strategies`, `backtest_runs`, `trade_journal_entries`, `alert_rules`, `notifications`, `agent_workflow_runs`, `agent_task_logs`, `research_reports`, `risk_assessments`, `audit_logs`.
