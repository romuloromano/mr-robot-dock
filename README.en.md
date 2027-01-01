# mr-robot-dock

> A **local-first command deck** that repurposes spare smartphones into a desk-side control and productivity hub, powered by a single-terminal Python server.

Versão em Português: [README.md](README.md)

---

## Key Features

**mr-robot-dock** delivers a clean, mobile-first PWA interface across **5 tabs**:

- **`PULSE` — System Telemetry**
  - Real-time monitoring of **CPU**, **RAM**, **Network** (down/up), **Disks** (with usage bars), **Uptime**, and **Top RAM Processes**.
  - High-usage alerts and local **Health Checks** (`personal-assistant :8080`, `byte-pocket-server :8000`, and `ollama :11434`).
- **`MACRO` — 12 Windows Shortcuts**
  - One-tap launching for apps, folders, and URLs straight from your phone (`VS Code`, `Terminal`, `Assistant`, `IntelliJ`, `Chrome`, `Gemini Desktop`, `Ollama`, `Projects`, `GitHub`, `LinkedIn`, `Gmail`, and `Lock PC`).
- **`MIDIA` — Remote Control & Clipboard (Pip-Boy style)**
  - Native Windows media and volume controls (`Play/Pause`, `Previous`, `Next`, `Vol -`, `Vol +`, `Mute`).
  - **PC ↔ Phone Clipboard bridge**: push links/text from your phone straight into the PC clipboard or pull from the PC back to your phone over your local network.
- **`TASKS` — Tasks & Focus**
  - Built-in **Pomodoro** timer (25 min) and task tracking persisted locally in JSON (`data/tasks.json`).
- **`AGENT` — Local Ollama**
  - Direct text chat with local **Ollama (`:11434`)** models enriched with live PC telemetry and pending tasks context.
  - **`ollama ps`** monitor showing models currently loaded in memory (RAM/VRAM) with an **`UNLOAD`** button (`keep_alive: 0`).

---

## Architecture

Modular **Python 3** backend using only the standard library plus `psutil` (zero heavy server frameworks):

```text
mr-robot-dock/
├── server.py               # HTTP server, REST routes, macros, media & clipboard
├── modules/
│   ├── telemetry.py        # System metrics collection via psutil
│   ├── tasks.py            # Local JSON task persistence
│   └── agent.py            # Ollama REST integration (/api/tags, /api/ps, /api/chat)
├── web/
│   ├── index.html          # Mobile-first PWA interface (5 tabs)
│   └── manifest.json       # Web app manifest for full-screen mobile usage
├── README.md
└── README.en.md
```

---

## Getting Started

### Prerequisites
- **Windows** (for native macros, media keys, and clipboard integration)
- **Python 3.10+**
- `psutil`
- *(Optional)* **Ollama** running at `[http://127.0.0.1:11434](http://127.0.0.1:11434)` for the `AGENT` tab

### Run

```powershell
# 1. Create and activate a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Install the only external dependency
pip install psutil

# 3. Start the server
python server.py
```

The terminal will print both URLs:
- **Local PC:** `[http://127.0.0.1:8090](http://127.0.0.1:8090)`
- **Smartphone (same Wi-Fi network):** `http://<YOUR_LOCAL_IP>:8090`

Tip: open the URL on your smartphone and add it to your home screen for a full-screen app experience.

---

## Pre-built Executable (Windows)

Don't want to set up Python? Download the ready-to-use standalone Windows build (`mr-robot-dock.exe`):

1. Go to the [Releases](https://github.com/romuloromano/mr-robot-dock/releases) tab.
2. Download `mr-robot-dock-v2.1-windows.zip` from the latest release.
3. Extract it and double-click `mr-robot-dock.exe`.
4. Open the URL shown in the terminal (`http://<YOUR_LOCAL_IP>:8090`) on your smartphone.

### Building the `.exe` from source (PyInstaller)

```powershell
pip install pyinstaller
pyinstaller --onefile --name "mr-robot-dock" --add-data "web;web" server.py
```

The standalone executable will be generated in `dist\mr-robot-dock.exe`.

---

## License

MIT