# A2A Demo Project

A small multi-agent web-scraping demo built with [AgentStack](https://github.com/AgentOps-AI/AgentStack) and [CrewAI](https://github.com/crewAIInc/crewAI). Two Claude-powered agents work in sequence: one scrapes a web page with [Firecrawl](https://www.firecrawl.dev/) and saves it as markdown, and the other summarizes the result. Runs are traced with [AgentOps](https://www.agentops.ai/).

## Repository layout

| Path | Purpose |
|---|---|
| `webscrapper_agent/` | The actual project (CrewAI crew, configs, its own `pyproject.toml` and `.venv`). |
| `src/a2a_demo_project/` | Empty stub package from `uv init`; not used. |

## How it works

| Agent | Task | Output |
|---|---|---|
| `scrapper` | `scrapping`: scrape the target URL with Firecrawl and extract the content | Markdown in `webscrapper_agent/output_markdown_files/` |
| `summarizer` | `summariser`: condense the extracted content | Markdown summary in `output_summary_files/` |

Both agents use `anthropic/claude-sonnet-5-5`, and the crew runs with `Process.sequential`. Agents, tasks and the target URL are defined in `webscrapper_agent/src/config/` (`agents.yaml`, `tasks.yaml`), and the wiring is in `webscrapper_agent/src/crew.py`.

## Setup

Requires [uv](https://docs.astral.sh/uv/) and Python 3.10+ (the project venv uses 3.12).

```bash
cd webscrapper_agent
uv sync
cp .env.example .env   # then fill in the keys below
```

Keys in `webscrapper_agent/.env` (uncomment the lines in `.env.example`):

- `ANTHROPIC_API_KEY`: for the Claude models
- `FIRECRAWL_API_KEY`: for scraping
- `AGENTOPS_API_KEY`: for tracing

`.env` is git-ignored. Don't commit it.

## Run

```bash
cd webscrapper_agent
.venv/bin/python src/main.py
```

This makes real Anthropic and Firecrawl API calls, so it costs money. AgentOps prints a session replay link when the run starts.

To change the page being scraped, edit the URL in `webscrapper_agent/src/config/tasks.yaml`.

## Dependency notes

- `agentstack` 0.3.7 pins an old `crewai` (0.118), which current Claude models reject. `webscrapper_agent/pyproject.toml` overrides these pins with `[tool.uv] override-dependencies` to use `crewai>=1.15`. `agentstack` therefore runs outside its tested versions, and only `src/main.py` has been verified. `agentstack run` hasn't been re-tested.
- `opentelemetry-exporter-otlp-proto-http` is pinned below 1.45 because AgentOps 0.4.21 breaks on newer versions with `'AuthenticatedOTLPExporter' object has no attribute '_headers'`. Remove the pin once AgentOps supports them.

See `CLAUDE.md` for more detail on the architecture and known gotchas.
