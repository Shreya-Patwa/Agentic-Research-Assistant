from langchain_groq import ChatGroq
from langchain_core.runnables import Runnable
from app.core.config import get_settings
from app.core.logger import get_logger

logger = get_logger(__name__)


def get_llm(temperature: float = 0.0, use_fallback: bool = True) -> Runnable:
    """
    Initialize Groq Chat LLM with optional automatic fallback to a lighter model
    if rate limits or transient API errors occur.
    """
    settings = get_settings()

    primary_llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.primary_model,
        temperature=temperature,
        max_retries=2,
    )

    if not use_fallback:
        return primary_llm

    fallback_llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.fallback_model,
        temperature=temperature,
        max_retries=2,
    )

    return primary_llm.with_fallbacks([fallback_llm])