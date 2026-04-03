"""PDF metadata updater.

Uses PyMuPDF (fitz) to write the validated metadata directly into the PDF file.
No AI agents are involved in this step.

Metadata fields written:
    - title
    - author  (joined from the authors list)
    - publisher / subject
    - publication_date / creationDate
    - isbn + language  (stored in keywords)
"""

from pathlib import Path
from typing import Any

import fitz  # PyMuPDF


def update_pdf_metadata(pdf_path: Path, metadata: dict[str, Any]) -> None:
    pass
