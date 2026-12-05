# Installation Guide

## Prerequisites
- Python 3.12+ (tested on Python 3.14.6)
- Node.js 20+ (tested on Node v24.18.0)
- Java 17 + Android SDK (API 35) for Android builds
- Docker & Docker Compose (optional, for containerized PostgreSQL/TimescaleDB, Redis, Celery, Nginx)

## Quick Setup
- Windows PowerShell: `./scripts/setup_dev.ps1`
- Linux/macOS: `./scripts/setup_dev.sh`
- Copy `.env.example` to `.env` and set `SECRET_KEY` and any optional data/LLM keys.
