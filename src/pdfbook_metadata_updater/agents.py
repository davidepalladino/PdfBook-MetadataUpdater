"""CrewAI agent definitions.

Agents:
    - search_agent:  Given a book title, searches the web for metadata
                     (authors, publisher, publication date, ISBN, language).
    - verify_agent:  Cross-checks the collected metadata against additional
                     web sources to confirm accuracy.
"""

from crewai import Agent


def create_search_agent() -> Agent:
    pass


def create_verify_agent() -> Agent:
    pass
