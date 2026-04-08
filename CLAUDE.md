# PdfBook-MetadataUpdater
CLI tool to search, verify and update metadata in PDF book files using CrewAI agents.

## Architecture
Two sequential CrewAI agents followed by a manual PDF update step:

1. **search_agent** (`agents.py`) — searches the web for book metadata given a title and publisher.
2. **verify_agent** (`agents.py`) — cross-checks the collected metadata against additional sources.
3. **User confirmation** (`main.py`) — displays metadata as JSON; loops back if rejected.
4. **pdf_updater** (`pdf_updater.py`) — writes validated metadata into the PDF via PyMuPDF (no agent).

### Metadata fields
| Field            | Key                |
|------------------|--------------------|
| Title            | `title`            |
| Authors          | `authors` (list)   |
| Publisher        | `publisher`        |
| Publication date | `publication_date` |
| ISBN             | `isbn`             |
| Language         | `language`         |

## Project Structure
```
src/pdfbook_metadata_updater/
├── __init__.py
├── main.py          # argparse CLI, confirmation loop
├── agents.py        # create_search_agent(), create_verify_agent()
├── tasks.py         # create_search_task(), create_verify_task()
├── crew.py          # BookMetadataCrew.run() → dict
├── tui.py           # terminal UI for file selection and publisher typing
└── pdf_updater.py   # update_pdf_metadata(pdf_path, metadata)
tests/
Makefile
pyproject.toml
ruff.toml
```

## Dev Commands
| Command              | Action                                   |
|----------------------|------------------------------------------|
| `make install`       | Create / reuse virtualenv                |
| `make install-clean` | Fresh virtualenv                         |
| `make sync`          | Install dependencies from pyproject.toml |
| `make lint`          | `uvx ruff check .`                       |
| `make format`        | `uvx ruff format .`                      |
| `make type-check`    | `uvx mypy src/`                          |
| `make build`         | Build wheel/sdist                        |

## Stack

- **Package manager**: UV
- **AI framework**: CrewAI + crewai-tools
- **PDF library**: PyMuPDF (`fitz`)
- **Linter / formatter**: Ruff
- **Type checker**: mypy
- **Tests**: pytest
- **Python**: ≥ 3.10
