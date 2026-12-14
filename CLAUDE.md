# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Layout

The git root holds only a stub `uv` package (`src/a2a_demo_project/`, Python 3.14). All real work is in **`webscrapper_agent/`**, an [AgentStack](https://github.com/AgentOps-AI/AgentStack) + CrewAI project with its own `pyproject.toml`, `uv.lock` and `.venv` (Python 3.12). Run everything from `webscrapper_agent/` and use its `.venv`, not the root one.

## Commands

Run from `webscrapper_agent/`:

```bash
uv sync                       # install deps into webscrapper_agent/.venv
.venv/bin/python src/main.py  # run the crew (calls real Anthropic + Firecrawl APIs)
agentstack run                # AgentStack's wrapper for the same thing (untested since the crewai upgrade)
```

`main.py` also defines `train()`, `replay()` and `test()`, which read `sys.argv` (e.g. `test()` takes `n_iterations` and `eval_llm`, a LiteLLM name such as `anthropic/claude-sonnet-5-5`). These are not exercised; only `run()` has been verified end to end. There is no test suite or linter configured.

Required keys in `webscrapper_agent/.env` (see `.env.example`): `ANTHROPIC_API_KEY`, `FIRECRAWL_API_KEY`, `AGENTOPS_API_KEY`. Never print or commit `.env`.

## Architecture

- `src/main.py`: calls `agentops.init(...)` at import time, builds the crew once at module level, `run()` kicks it off with `agentstack.get_inputs()` (from `src/config/inputs.yaml`).
- `src/crew.py`: a `@CrewBase` class. Agents and tasks are loaded from `src/config/agents.yaml` and `tasks.yaml`, keyed by method name. The `@agent`/`@task` decorators inject `agents_config`, `tasks_config`, `self.agents` and `self.tasks` at runtime, so Pylance cannot see them; this is why `crew.py` has `# type: ignore[...]` comments and an explicit `tasks_config` annotation. Don't remove them.
- Tools come from `agentstack.tools['firecrawl']` (registered in `agentstack.json`; `src/tools/` is for custom tools).
- Two agents (`scrapper`, `summarizer`) and two tasks (`scrapping`, `summariser`), run with `Process.sequential`. Task order follows method definition order in `crew.py`, where `summariser` is currently defined before `scrapping`.

## Gotchas

- **`llm:` in `agents.yaml` is only honoured because `crew.py` passes `llm=config['llm']` to `Agent(...)`.** The AgentStack template omits it, in which case CrewAI silently falls back to OpenAI and fails with an `OPENAI_API_KEY` error. Keep it when adding agents. `agentstack.json`'s `default_model` is still the Groq model and is unused.
- **Dependency overrides are deliberate.** `agentstack` 0.3.7 pins `crewai==0.118.0`, which sends assistant-message prefill that current Claude models reject (400). `[tool.uv] override-dependencies` in `pyproject.toml` forces `crewai>=1.15`, `crewai-tools`, `litellm` and `tomli` past those pins, so `agentstack` runs outside its tested versions. The original `pyproject.toml`/`uv.lock` were backed up in the session scratchpad only.
- **`opentelemetry-exporter-otlp-proto-http<1.45` is pinned** because AgentOps 0.4.21's exporter reads `self._headers`, which OpenTelemetry 1.45 removed (otherwise: `'AuthenticatedOTLPExporter' object has no attribute '_headers'`). Drop the pin once AgentOps supports newer OTel.
- crewai 1.x needs the `anthropic` package for `anthropic/...` models. Install with `uv add`, not `uv pip install`, which targets the wrong environment.
- Model IDs retire: `claude-3-opus` returns 404 and `claude-sonnet-4-5` is retired. Both agents use `anthropic/claude-sonnet-5-5`.
- In crewai 1.x, `Crew.test()` takes `eval_llm`, not `openai_model_name`.
- The task descriptions in `tasks.yaml` hard-code a Domain.com.au URL in braces; `output_markdown_files/` holds scraped output and `agentops.log` is generated.
