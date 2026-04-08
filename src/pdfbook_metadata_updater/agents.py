"""CrewAI agent definitions.

Agents:
    - search_agent:  Given a book title, searches the web for metadata
                     (authors, publication date, ISBN, language).
    - verify_agent:  Cross-checks the collected metadata against additional
                     web sources to confirm accuracy.
"""

import os

from crewai import Agent, LLM
from crewai.tools import BaseTool


def create_search_agent(tools: list[BaseTool]) -> Agent:
    """
    Creates a configured Search Agent ready to perform literary metadata searches.

    :param tools: A list of tools that the agent will have access to for searching.
    :type tools: list[BaseTool]
    :return: An initialized Agent object configured for searching book metadata.
    :rtype: Agent
    """
    return Agent(
        role="Search Agent",
        goal="Meticulously search official sources to find comprehensive and accurate metadata (authors, publication "
             "date, ISBN, language and subject) for a given book title and publisher.",
        backstory="You are an expert literary researcher with a knack for finding precise book metadata. "
                  "Your goal is to meticulously search official stores to find comprehensive details for a given book "
                  "title and publisher. You must extract all required fields (authors, publication date, "
                  "ISBN, language) completely and accurately, without including extraneous words before or after "
                  "the input.",
        llm=LLM(
            model=os.getenv("SEARCH_AGENT_MODEL", "ollama/gemma4:e2b"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
            temperature=0.5,
        ),
        tools=tools,
        verbose=True,
        allow_delegation=False
    )


def create_verify_agent(tools: list[BaseTool]) -> Agent:
    """
    Create a new Agent configured specifically for verification tasks.

    :param tools: A list of tools to be provided to the agent for cross-referencing.
    :type tools: list[BaseTool]
    :return: An initialized Agent object ready for verification tasks.
    :rtype: Agent
    """
    return Agent(
        role="Verification Agent",
        goal="Meticulously cross-check the metadata (authors, publication date, ISBN, language and subject) "
             "collected by the search agent against additional web sources to confirm its accuracy.",
        backstory="You are an expert fact-checker and literary analyst. Your task is to take the metadata "
                  "gathered by another agent and perform rigorous cross-referencing using search tools to ensure all "
                  "details are accurate and sourced from reliable web information. You must be critical and confirm "
                  "all extracted fields.",
        llm=LLM(
            model=os.getenv("VERIFY_AGENT_MODEL", "ollama/gemma4:e4b-it-q8_0"),
            base_url=os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434"),
            temperature=0.3,
        ),
        tools=tools,
        verbose=True,
        allow_delegation=False
    )
