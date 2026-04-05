"""CrewAI crew definition.

The crew runs two sequential tasks:
    1. search_task  → search_agent  : collects raw metadata from the web.
    2. verify_task  → verify_agent  : cross-checks and validates the metadata.

The final output is a dict ready to be shown to the user and, upon confirmation,
passed to pdf_updater.update_pdf_metadata().
"""

from crewai import Crew, Process
from crewai.tools import BaseTool
from crewai_tools import SerperDevTool
from pdfbook_metadata_updater.agents import create_verify_agent, create_search_agent
from pdfbook_metadata_updater.tasks import create_search_task, create_verify_task
from typing import Any


class BookMetadataCrew:
    _crew: Crew

    def __init__(self) -> None:
        tools: list[BaseTool] = [SerperDevTool()]

        search_agent = create_search_agent(tools)
        verify_agent = create_verify_agent(tools)

        search_task = create_search_task(tools, search_agent)
        verify_task = create_verify_task(tools, verify_agent)

        self._crew = Crew(
            agents=[search_agent, verify_agent],
            tasks=[search_task, verify_task],
            process=Process.sequential,
            verbose=True
        )

    def run(self, title: str, publisher: str) -> dict[str, Any]:
        result = self._crew.kickoff(inputs={
            'title': title,
            'publisher': publisher
        })

        return result.json_dict
