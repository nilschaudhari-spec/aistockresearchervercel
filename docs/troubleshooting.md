# Troubleshooting

- **Windows PowerShell `npm` script policy error**: Use `npm.cmd` (as configured in `scripts/*.ps1`).
- **Market Data / LLM shows `unconfigured`**: Expected when external API keys are empty in `.env`. Configure credentials or use local stored historical fixtures for offline testing.
- **Android Emulator Backend Connectivity**: Ensure FastAPI listens on `0.0.0.0:8000` so `10.0.2.2:8000` is reachable from the emulator.
