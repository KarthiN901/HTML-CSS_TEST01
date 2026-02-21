# VFX Studio Production Tracking (Offline-Ready)

A lightweight production tracking web app for VFX studios with:
- **Server**: Python (standard library only) + SQLite
- **Client**: HTML/CSS/JS dashboard served by the same server
- **Offline setup**: no internet required after copying this repository

## Features
- Create and track projects (status + due date)
- Create and track shots/tasks per project
- Store data locally in `data/vfx_studio.db`
- Single-command setup and run scripts

## Requirements
- Python 3.9+

## Offline Installation

```bash
./scripts/setup_offline.sh
```

## Run

```bash
./scripts/run_server.sh
```

Open `http://localhost:8080` in your browser.

## API (local)
- `GET /api/projects`
- `POST /api/projects`
- `GET /api/shots`
- `POST /api/shots`

## Project structure

```text
client/   # front-end files
server/   # Python server + DB initialization
scripts/  # offline setup and server run commands
data/     # SQLite DB (created after setup)
```
