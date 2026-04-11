"""CrewAI task definitions.

Tasks:
    - search_task:  Assigned to the search agent. Finds book metadata for a given title and publisher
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
from crewai.agents.agent_builder.base_agent import BaseAgent
from crewai.tools import BaseTool
from pydantic import BaseModel
from typing import Sequence


def create_search_task(tools: list[BaseTool], agent: BaseAgent) -> Task:
    """
    Create a search task based on provided tools and an agent.

    :param tools: A list of tools to be used in the search.
    :param agent: The agent to be used for performing the search.
    :return: The resulting Task object.
    """
    return Task(
        description="Search on web only official sources to accurately find the authors, publication date, ISBN, "
                    "and language for the following book '{title}' published by '{publisher}'. Do not use unofficial sources.",
        expected_output='A JSON object with the following keys: "title", "authors" (array of strings), "publisher" '
                        '(string), "publication_date" (string as YYYY-MM-DDTHH:mm:ss), "isbn" (string), "language" (string) '
                        'and "subject" (string).'
                        'The "language" must be in two letters, e.g. "it" or "en". All fields are required.',
        tools=tools,
        agent=agent,
        output_json=_MetadataResult,
    )


def create_verify_task(tools: list[BaseTool], agent: BaseAgent) -> Task:
    """
    :summary: Create a task requiring a crosscheck validation based on previous JSON results for book information.
    :param tools: A list of tools to be used in the task.
    :param agent: The agent to which the task is assigned.
    :return: An instance of Task representing the generated verification task.
    """
    return Task(
        description="Using the previous JSON result, make a crosscheck on web to validate the info for the book '{title}', "
                    "published by '{publisher}'. All fields must be provided.",
        expected_output='A JSON object with the following keys: "title", "authors" (array of strings), "publisher" '
                        '(string), "publication_date" (string as YYYY-MM-DDTHH:mm:ss), "isbn" (string), "language" (string) '
                        'and "subject" (string).'
                        'The "language" must be in two letters, e.g. "it" or "en". All fields are required.',
        tools=tools,
        agent=agent,
        output_json=_MetadataResult,
        human_input=True,
    )


class _MetadataResult(BaseModel):
    title: str
    authors: Sequence[str]
    publisher: str
    publication_date: str
    isbn: str
    language: str
    subject: str
