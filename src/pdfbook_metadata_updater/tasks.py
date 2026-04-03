"""CrewAI task definitions.

Tasks:
    - search_task:  Assigned to the search agent. Finds book metadata for a given title.
    - verify_task:  Assigned to the verify agent. Validates the metadata found by search_task.

Expected output schema for both tasks:
    {
        "title": "string",
        "authors": ["string"],
        "publisher": "string",
        "publication_date": "YYYY or YYYY-MM-DD",
        "isbn": "string",
        "language": "string"
    }
"""

from crewai import Task


def create_search_task(title: str) -> Task:
    pass


def create_verify_task(title: str) -> Task:
    pass
