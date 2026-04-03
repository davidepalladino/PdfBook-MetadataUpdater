# PdfBook-MetadataUpdater

A CLI tool that uses **CrewAI** agents to search and verify book metadata on the web, then writes the validated information into a PDF file's metadata.

## How it works

```
Input: <pdf_path> <title>
         │
         ▼
┌─────────────────────┐
│   Search Agent      │  Searches the web for: authors, publisher,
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
│       └── pdf_updater.py   # PDF metadata writer (PyMuPDF)
├── tests/
├── Makefile
└── pyproject.toml
```

## Setup

```bash
# Create virtual environment
make install

# Install dependencies
make sync
```

> Requires an API key for the web search tool used by the agents (e.g. `SERPER_API_KEY`).
> Add it to a `.env` file at the project root.

## Usage

```bash
uv run pdfbook-updater path/to/book.pdf "Book Title"
```

## Development

| Command          | Description                  |
|------------------|------------------------------|
| `make sync`      | Install / sync dependencies  |
| `make lint`      | Run Ruff linter              |
| `make format`    | Run Ruff formatter           |
| `make type-check`| Run mypy type checker        |
| `make build`     | Build wheel/sdist            |
