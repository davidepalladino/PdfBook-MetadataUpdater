# PdfBook-MetadataUpdater
A CLI tool that uses **CrewAI** agents to search and verify book metadata on the web, then writes the validated
information into a PDF file's metadata. This is compliant with "Evaluator–optimizer loop" pattern.

**Disclaimer:** This project is experimental and is designed for practicing concepts related to a [specific
certification](https://www.educative.io/path/become-an-agentic-ai-expert). The code may require significant improvement.

## How it works
```
Input: <pdf_path> <publisher> [<title>] OR <dir_path>
         │
         ▼
┌─────────────────────┐
│   Search Agent      │  Searches the web for: authors, 
│                     │  publication date, ISBN, language.
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│   Verify Agent      │  Cross-checks the collected metadata against
│                     │  additional sources for accuracy.
└────────┬────────────┘
         │
         ▼
   Show JSON result
   Ask user confirmation
         │
    ┌────┴────┐
   yes       no
    │         │
    ▼         └──► restart from Search Agent
Update PDF
 metadata
```

## Project Structure
```
PdfBook-MetadataUpdater/
├── src/
│   └── pdfbook_metadata_updater/
│       ├── __init__.py
│       ├── main.py          # CLI entry point
│       ├── agents.py        # CrewAI agent definitions
│       ├── tasks.py         # CrewAI task definitions
│       ├── crew.py          # Crew orchestration
│       ├── tui.py           # Terminal UI to simplify the input
│       └── pdf_updater.py   # PDF metadata writer (PyMuPDF)
├── Makefile
├── ruff.toml
└── pyproject.toml
```

## Setup & Prerequisites
Before running the tool, please ensure the following prerequisites are met:

### 1. Environment Variables
The following environment variables must be set in a `.env` file located in the project root:

- **Web Search API Key**: Required for the search tool (`SERPER_API_KEY`).
- **LLM Model Configuration**: Define the models for the search and verification agents.
    - _Defaults_: `SEARCH_AGENT_MODEL=ollama/gemma4:e2b` and `VERIFY_AGENT_MODEL=ollama/gemma4:e4b-it-q8_0`
- **Base URL**: The local base URL for the Ollama service (default: `OLLAMA_BASE_URL=http://127.0.0.1:11434`)

### 2. Installation
```bash
# Create virtual environment
make install

# Install dependencies
make sync
```

## Usage
**Note:** If title isn't provided, uses the name file without extension.

### Fast road
```bash
uv run pdfbook-updater --input=<path/to/pdf> --publisher=<publisher> [--title=<title>]
```


### Terminal UI
```bash
uv run pdfbook-updater --tui --input=<path/to/folder> 

```

## Development
| Command           | Description                 |
|-------------------|-----------------------------|
| `make sync`       | Install / sync dependencies |
| `make lint`       | Run Ruff linter             |
| `make format`     | Run Ruff formatter          |
| `make type-check` | Run mypy type checker       |
| `make build`      | Build wheel/sdist           |
