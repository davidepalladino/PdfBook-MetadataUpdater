"""CrewAI crew definition.

The crew runs two sequential tasks:
    1. search_task  → search_agent  : collects raw metadata from the web.
    2. verify_task  → verify_agent  : cross-checks and validates the metadata.

The final output is a dict ready to be shown to the user and, upon confirmation,
passed to pdf_updater.update_pdf_metadata().
"""

from typing import Any

from crewai import Crew


class BookMetadataCrew:
    def __init__(self, title: str) -> None:
        self.title = title

    def run(self) -> dict[str, Any]:
        pass
