"""CLI entry point.

Usage:
    pdfbook-updater --input=<path/to/pdf> --publisher=<publisher> [--title=<title>]

Flow:
    1. Run the CrewAI crew to search and verify metadata for the given title.
    2. Display the result as JSON and ask the user for confirmation.
    3. If confirmed, update the PDF metadata and exit.
    4. If rejected, restart from step 1.
"""
import argparse
from pathlib import Path
from pdfbook_metadata_updater.crew import BookMetadataCrew
from pdfbook_metadata_updater.pdf_updater import update_pdf_metadata


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=str, required=True)
    parser.add_argument("--title", type=str, required=False, default="")
    parser.add_argument("--publisher", type=str, required=True)
    args = parser.parse_args()

    crew = BookMetadataCrew()
    metadata = crew.run(args.title if args.title != "" else Path(args.input).stem, args.publisher)

    update_pdf_metadata(Path(args.input), metadata)


if __name__ == "__main__":
    main()
