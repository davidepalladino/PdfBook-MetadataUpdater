"""CLI entry point.

Usage (direct mode):
    uv run pdfbook-updater --input=<path/to/pdf> --publisher=<publisher> [--title=<title>]

Usage (browser mode):
    uv run pdfbook-updater --tui --input=<path/to/folder>

Flow (direct):
    1. Run the CrewAI crew to search and verify metadata for the given title.
    2. Display the result as JSON and ask the user for confirmation.
    3. If confirmed, update the PDF metadata and exit.
    4. If rejected, restart from step 1.

Flow (tui):
    1. Open a Midnight Commander-style file picker to select a PDF.
    2. Open a TUI text prompt to enter the publisher.
    3. Continue as in direct mode from step 1.
"""
import argparse
import sys
from pathlib import Path

from pdfbook_metadata_updater.crew import BookMetadataCrew
from pdfbook_metadata_updater.pdf_updater import update_pdf_metadata
from pdfbook_metadata_updater.tui import FileBrowser, TextInputPrompt

_APP_TITLE = "PdfBook Metadata Updater"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str, required=True)
    parser.add_argument("--title", type=str, required=False, default="")
    parser.add_argument("--publisher", type=str, required=False, default="")
    parser.add_argument("--tui", action="store_true", default=False)
    args = parser.parse_args()

    if args.tui:
        # ── TUI mode ──────────────────────────────────────────────────
        input_path = Path(args.input)
        if not input_path.is_dir():
            parser.error(f"--input must be a directory in --tui mode: {args.input}")

        selected = FileBrowser(
            directory=input_path,
            title=_APP_TITLE,
            file_filter=lambda p: p.suffix.lower() == ".pdf",
        ).run()
        if selected is None:
            print("No file selected.")
            sys.exit(0)

        publisher = TextInputPrompt(
            question="Publisher",
            title=_APP_TITLE,
        ).run()
        if publisher is None or not publisher.strip():
            print("Publisher is mandatory and was not provided.")
            sys.exit(0)

        title = TextInputPrompt(
            question="Title",
            hint="Leave empty to get the title from the file name.",
            title=_APP_TITLE,
        ).run()
        if title is None or not title.strip():
            title = selected.stem

        pdf_path = selected
    else:
        # ── Direct mode ───────────────────────────────────────────────────
        if not args.publisher:
            parser.error("--publisher is mandatory in direct mode")

        input_path = Path(args.input)
        if not input_path.is_file():
            parser.error(f"--input must be a file: {args.input}")

        pdf_path  = input_path
        title     = args.title if args.title else pdf_path.stem
        publisher = args.publisher

    crew = BookMetadataCrew()
    metadata = crew.run(title.strip(), publisher.strip())
    update_pdf_metadata(pdf_path, metadata)


if __name__ == "__main__":
    main()
