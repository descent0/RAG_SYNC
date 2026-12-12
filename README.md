# AI Research Agent

A command-line research agent that searches the web, extracts readable source content, and generates a grounded answer through Groq.

## Setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Add `GROQ_API_KEY` to `.env`, then run:

```powershell
python main.py "How do transformer models handle context windows?"
```

Optional arguments:

```powershell
python main.py "Your question" --sources 5 --chars 12000
```

## Test

```powershell
python -m unittest discover -s tests -v
```

## Project Layout

```text
app/
  cli.py          Command-line orchestration
  config.py       Environment configuration
  services/       Search, extraction, and LLM integrations
tests/            Unit tests
main.py           Program entry point
```
