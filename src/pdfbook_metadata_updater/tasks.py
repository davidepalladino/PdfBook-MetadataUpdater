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


def create_search_task(tools: [Tool], agent: Agent) -> Task:
    return Task(
        description="Search only official sources to accurately find the authors, publisher, publication date, ISBN, "
                    "and language for the given book title. Do not use unofficial sources.",
        expected_output='A JSON object with the following keys: "authors" (array of strings), "publisher" (string), '
                        '"publication_date" (ISO 8601 datetime), "isbn" (string), and "language" (string).',
        tools=[tools],
        agents=[agent],
    )


def create_verify_task(tools: [Tool], agent: Agent) -> Task:
    return Task(
        description="Using the previous JSON result, make a crosscheck to validate the info.",
        expected_output='A JSON object with the following keys: "authors" (array of strings), "publisher" (string), '
                        '"publication_date" (ISO 8601 datetime), "isbn" (string), and "language" (string).',
        tools=[tools],
        agents=[agent],
        human_input=True,
    )
