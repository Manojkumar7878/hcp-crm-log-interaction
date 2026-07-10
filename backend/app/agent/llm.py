"""
Thin wrapper around Groq's OpenAI-compatible chat completions API.
Docs: https://console.groq.com/docs/models
"""
from langchain_groq import ChatGroq

from app.config import settings


def get_llm(large: bool = False):
    """
    Returns a LangChain-compatible Groq chat model.
    - gemma2-9b-it: fast, default model for structured extraction / summarization.
    - llama-3.3-70b-versatile: used for tasks needing broader reasoning/context.
    """
    model = settings.GROQ_MODEL_LARGE if large else settings.GROQ_MODEL
    return ChatGroq(
        api_key=settings.GROQ_API_KEY,
        model=model,
        temperature=0.2,
    )
