[English](README.en.md) | **Português**

# mr-robot-dock

Command deck **local-first** modular para reaproveitar um smartphone antigo como painel de produtividade na mesa, rodando em **um único terminal** com Python + PWA (modo tela cheia).

## Recursos

- **PULSE:** Telemetria em tempo real (CPU, RAM, rede ↓/↑, discos com barra de progresso, uptime, top processos e status de serviços locais).
- **MACRO:** Grade de 12 atalhos locais para Windows (VS Code, Terminal, IntelliJ, Chrome, Gemini, Ollama Serve, Pasta Projetos, GitHub, LinkedIn, Gmail, Assistant e Lock PC).
- **TASKS:** Gestão de tarefas do dia com persistência local em JSON e timer Pomodoro integrado.
- **AGENT:** Terminal de chat conectado diretamente ao **Ollama** local (`http://127.0.0.1:11434`), com seletor de modelos e contexto automático do PC e das tarefas.

## Estrutura do Projeto

- `server.py` — Roteador HTTP central (`0.0.0.0:8090`)
- `modules/telemetry.py` — Coleta de métricas via `psutil`
- `modules/tasks.py` — Persistência local de tarefas (`data/tasks.json`)
- `modules/agent.py` — Integração nativa com a API do Ollama
- `web/manifest.json` — Manifesto PWA
- `web/index.html` — Interface OLED mobile-first com Fullscreen API

## Como Executar

    python -m venv venv
    .\venv\Scripts\Activate.ps1
    pip install psutil
    python server.py

Acesse pelo endereço exibido no terminal (ex.: `http://192.168.x.x:8090`) no navegador do smartphone e adicione à tela inicial.

## Avisos

- **Rede local:** Projetado para uso em **LAN privada/confiável** (não possui autenticação por padrão).
- **Caminhos locais:** Ajuste o caminho da macro `open_projects` em `server.py` (atualmente `D:\Projetos`) para a sua pasta de projetos.
