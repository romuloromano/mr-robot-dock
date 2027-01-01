# mr-robot-dock

> **Local-first command deck** para reaproveitar smartphones parados como painel de controle e produtividade na mesa, rodando em um único terminal Python.

English version: [README.en.md](README.en.md)

---

## Principais Funcionalidades

O **mr-robot-dock** oferece uma interface PWA mobile-first com **5 abas**:

- **`PULSE` — Telemetria do Sistema**
  - Monitoramento em tempo real de **CPU**, **RAM**, **Rede** (download/upload), **Discos** (com barras de uso), **Uptime** e **Top Processos por RAM**.
  - Alertas visuais para uso elevado e **Health Check** dos serviços locais (`personal-assistant :8080`, `byte-pocket-server :8000` e `ollama :11434`).
- **`MACRO` — 12 Atalhos Windows**
  - Disparo rápido de aplicativos, pastas e links direto pelo celular (`VS Code`, `Terminal`, `Assistant`, `IntelliJ`, `Chrome`, `Gemini Desktop`, `Ollama`, `Projetos`, `GitHub`, `LinkedIn`, `Gmail` e `Lock PC`).
- **`MIDIA` — Controle Remoto & Clipboard (estilo Pip-Boy)**
  - Controles de mídia e volume nativos do Windows (`Play/Pause`, `Anterior`, `Próxima`, `Vol -`, `Vol +`, `Mute`).
  - **Clipboard PC ↔ Celular**: envie textos/links do smartphone direto para a área de transferência do PC ou puxe do PC para o celular, 100% na rede local.
- **`TASKS` — Tarefas & Foco**
  - Timer **Pomodoro** integrado (25 min) e gerenciamento de tarefas persistidas localmente em JSON (`data/tasks.json`).
- **`AGENT` — Ollama Local**
  - Chat de texto direto com modelos locais do **Ollama (`:11434`)** com contexto dinâmico do PC e das tarefas pendentes.
  - Painel **`ollama ps`** exibindo os modelos carregados na memória (RAM/VRAM) com botão **`DESCARREGAR`** (`keep_alive: 0`).

---

## Arquitetura

Backend modular em **Python 3** usando apenas biblioteca padrão + `psutil` (zero frameworks pesados no servidor):

```text
mr-robot-dock/
├── server.py               # Servidor HTTP, rotas REST, macros, mídia e clipboard
├── modules/
│   ├── telemetry.py        # Coleta de métricas via psutil
│   ├── tasks.py            # Persistência de tarefas em JSON local
│   └── agent.py            # Integração REST com Ollama (/api/tags, /api/ps, /api/chat)
├── web/
│   ├── index.html          # Interface PWA mobile-first (5 abas)
│   └── manifest.json       # Manifesto para uso em tela cheia no smartphone
├── README.md
└── README.en.md
```

---

## Como Executar

### Pré-requisitos
- **Windows** (para as macros, teclas de mídia e clipboard nativos)
- **Python 3.10+**
- `psutil` instalado
- *(Opcional)* **Ollama** rodando em `[http://127.0.0.1:11434](http://127.0.0.1:11434)` para a aba `AGENT`

### Passo a passo

```powershell
# 1. Crie e ative o ambiente virtual
python -m venv venv
.\venv\Scripts\Activate.ps1

# 2. Instale a única dependência externa
pip install psutil

# 3. Suba o servidor
python server.py
```

O terminal exibirá os dois endereços:
- **PC Local:** `[http://127.0.0.1:8090](http://127.0.0.1:8090)`
- **Smartphone (mesma rede Wi-Fi):** `http://<SEU_IP_LOCAL>:8090`

Dica: no celular, abra o link no navegador e adicione à tela inicial para usar em modo app (tela cheia).

---

## Executável Pronto (Windows)

Não quer configurar o Python? Baixe a versão standalone pronta para Windows (`mr-robot-dock.exe`):

1. Acesse a aba [Releases](https://github.com/romuloromano/mr-robot-dock/releases).
2. Baixe `mr-robot-dock-v2.1-windows.zip` na última release.
3. Extraia e dê duplo clique em `mr-robot-dock.exe`.
4. Abra no celular o endereço exibido no terminal (`http://<SEU_IP_LOCAL>:8090`).

### Gerando o `.exe` a partir do código-fonte (PyInstaller)

```powershell
pip install pyinstaller
pyinstaller --onefile --name "mr-robot-dock" --add-data "web;web" server.py
```

O executável standalone será gerado em `dist\mr-robot-dock.exe`.

---

## Licença

MIT