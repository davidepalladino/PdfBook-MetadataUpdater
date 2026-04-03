"""CLI entry point.

Usage:
    pdfbook-updater <pdf_path> <title>

Flow:
    1. Run the CrewAI crew to search and verify metadata for the given title.
    2. Display the result as JSON and ask the user for confirmation.
    3. If confirmed, update the PDF metadata and exit.
    4. If rejected, restart from step 1.
"""


def main() -> None:
    pass
