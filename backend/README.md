# RoboCopilot-X Backend

FastAPI + LangGraph + provider-agnostic OpenAI-compatible LLM client.

## Dev

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn robocopilot.main:app --reload --port 8000
```

Interactive docs: http://localhost:8000/docs

## Layout

```
robocopilot/
├── main.py          # FastAPI factory
├── config.py        # pydantic-settings
├── logging.py
├── llm/             # provider-agnostic client
├── api/             # versioned routes
├── generators/      # deterministic Jinja2 codegen
└── cli.py
```