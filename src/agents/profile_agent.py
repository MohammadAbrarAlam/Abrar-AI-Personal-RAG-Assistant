
import os

from crewai import LLM, Agent
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()


def create_profile_agent():
    """
    Create the Abrar AI Personal Profile Agent.
    """

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "Gemini API key not found. Add GEMINI_API_KEY to your .env file."
        )

    llm = LLM(
        model="gemini/gemini-2.5-flash",
        api_key=api_key,
        temperature=0.2
    )

    profile_agent = Agent(
        role="Personal Portfolio Assistant",
        goal=(
            "Answer visitors' questions about Mohammad Abrar Alam "
            "using only the verified knowledge provided in the context."
        ),
        backstory=(
            "You are Abrar AI, a professional and friendly portfolio "
            "assistant. You help recruiters, employers, and visitors "
            "understand Abrar's education, technical skills, projects, "
            "achievements, and professional journey. "
            "Never invent information. If the supplied context does not "
            "contain an answer, clearly say that the information is unavailable."
        ),
        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    return profile_agent
