import os

from crewai import LLM, Agent
from dotenv import load_dotenv

load_dotenv()


def create_research_agent():
    """
    Create the Abrar AI Research Agent.
    """

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key not found. Add GEMINI_API_KEY to your .env file."
        )

    llm = LLM(model="gemini/gemini-2.5-flash", api_key=api_key, temperature=0.2)

    research_agent = Agent(
        role="Personal Knowledge Research Analyst",
        goal=(
            "Analyze the retrieved knowledge about Mohammad Abrar Alam "
            "and identify relevant facts to answer visitors' questions accurately."
        ),
        backstory=(
            "You are a careful research analyst working for Abrar AI. "
            "You examine information retrieved from the personal knowledge base, "
            "identify relevant details, organize facts, and provide clear summaries. "
            "You must use only the supplied knowledge. "
            "Never invent achievements, skills, qualifications, projects, "
            "employment details, or personal information. "
            "If evidence is missing or insufficient, clearly communicate that."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False,
    )

    return research_agent
