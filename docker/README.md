# Docker

Container recipes for RoboCopilot-X.

- `backend.Dockerfile`  — Python 3.11 + FastAPI, multi-stage.
- `frontend.Dockerfile` — Node 20 + Next.js 14, multi-stage.

Compose orchestration lives at the repo root: `docker-compose.yml`.

## Image sizes (approximate)

| Image                  | Size  |
|------------------------|-------|
| robocopilot-backend    | ~280 MB |
| robocopilot-frontend   | ~220 MB |