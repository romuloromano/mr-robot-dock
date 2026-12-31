**English** | [Português](README.md)

# mr-robot-dock

Modular **local-first** command deck to repurpose an old smartphone as a desk productivity hub, running in a **single terminal** with Python + PWA (fullscreen mode).

## Features

- **PULSE:** Real-time telemetry (CPU, RAM, network ↓/↑, disks with progress bars, uptime, top processes, and local service status).
- **MACRO:** 12-button Windows shortcut grid (VS Code, Terminal, IntelliJ, Chrome, Gemini, Ollama Serve, Projects folder, GitHub, LinkedIn, Gmail, Assistant, and Lock PC).
- **TASKS:** Daily task manager with local JSON persistence and built-in Pomodoro timer.
- **AGENT:** Chat terminal connected directly to local **Ollama** (`http://127.0.0.1:11434`), with model selector and automatic context from your PC and pending tasks.

## Project Structure

- `server.py` — Central HTTP router (`0.0.0.0:8090`)
- `modules/telemetry.py` — Metrics collection via `psutil`
- `modules/tasks.py` — Local task persistence (`data/tasks.json`)
- `modules/agent.py` — Native integration with the Ollama API
- `web/manifest.json` — PWA manifest
- `web/index.html` — Mobile-first OLED interface with Fullscreen API

## How to Run

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install psutil
    python server.py

Open the address shown in the terminal (e.g., `http://192.168.x.x:8090`) on your smartphone browser and add it to the home screen.

## Notes

- **Local network:** Designed for **private/trusted LAN** use (no authentication by default).
- **Local paths:** Update the `open_projects` macro path in `server.py` (currently `D:\Projetos`) to match your own projects folder.
