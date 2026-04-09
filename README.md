# Counting Damath RL Simulator

This repository contains the foundation for a Counting Damath simulator with:

- a deterministic game engine
- a FastAPI backend for state inspection and replay APIs
- a React web UI for board visualization
- an RL-ready package layout for later self-play training

## Project Layout

```text
src/damaths_sim/
  engine/
  api/
  rl/
web/
tests/
```

## Backend

Create a virtual environment and install the backend:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e .[dev]
uvicorn damaths_sim.api.main:app --reload
```

The API exposes:

- `GET /health`
- `GET /api/v1/game/initial-state`

## Frontend

The frontend is a Vite React app in `web/`.

```bash
cd web
npm install
npm run dev
```

Set `VITE_API_BASE_URL` if the API is not running on `http://localhost:8000`.

## Current Scope

This first scaffold includes:

- Counting Damath board constants
- sample initial state generation
- basic board rendering in the browser
- test coverage for board shape and initial state counts

The next implementation pass should add:

1. legal move generation
2. forced capture resolution
3. scoring on capture squares
4. dama promotion
5. RL environment and self-play loop
