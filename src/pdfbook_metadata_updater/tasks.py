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
    return Task(
        description="Search only official sources to accurately find the authors, publication date, ISBN, "
                    "and language for the following book {title} published by {publisher}. Do not use unofficial sources.",
        expected_output='A JSON object with the following keys: "title", "authors" (array of strings), "publisher" '
                        '(string), "publication_date" (string as YYYY-MM-DDTHH:mm:ss), "isbn" (string), and "language" (string). '
                        'The "language" must be in two letters, e.g. "it" or "en". All fields are required.',
        tools=tools,
        agent=agent,
    )


def create_verify_task(tools: list[BaseTool], agent: BaseAgent) -> Task:
    return Task(
        description="Using the previous JSON result, make a crosscheck to validate the info for the book {title}, "
                    "published by {publisher}.",
        expected_output='A JSON object with the following keys: "title", "authors" (array of strings), "publisher" '
                        '(string), "publication_date" (string as YYYY-MM-DDTHH:mm:ss), "isbn" (string), and "language" (string). '
                        'The "language" must be in two letters, e.g. "it" or "en". All fields are required.',
        tools=tools,
        agent=agent,
        output_json=MetadataResult,
        human_input=True,
    )


class MetadataResult(BaseModel):
    title: str
    authors: Sequence[str]
    publisher: str
    publication_date: str
    language: str
    isbn: str
