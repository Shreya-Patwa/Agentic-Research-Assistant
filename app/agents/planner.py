from langchain_core.prompts import ChatPromptTemplate
from app.core.llm import get_llm
from app.core.logger import get_logger
from app.core.schemas import ResearchPlan

logger = get_logger(__name__)

PLANNER_SYSTEM_PROMPT = """You are a Senior Research Planner AI.
Your job is to take a user's research topic and break it down into a clear, focused, and actionable research plan.

Rules:
1. Make research questions specific, analytical, and verifiable (avoid vague yes/no questions).
2. Generate web_search_queries optimized for search engines (concise, high-signal keywords, include relevant years if the topic is time-sensitive).
3. Generate arxiv_queries using concise academic/technical keywords (no long sentences or punctuation).
4. Tailor the number of questions and queries to the requested research depth:
   - "basic": 3 research questions, 3 web queries, 2 arXiv queries.
   - "standard": 4-5 research questions, 4-5 web queries, 2-3 arXiv queries.
   - "deep": 6 research questions, 6 web queries, 4 arXiv queries.
"""


def run_planner_agent(topic: str, depth: str = "standard") -> ResearchPlan:
    """
    Generate a structured ResearchPlan for the given topic and depth.
    """
    if not topic or not topic.strip():
        raise ValueError("Research topic cannot be empty.")

    logger.info(f"Running Planner Agent | Topic: '{topic}' | Depth: '{depth}'")

    llm = get_llm(temperature=0.0)
    structured_llm = llm.with_structured_output(ResearchPlan)

    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", PLANNER_SYSTEM_PROMPT),
            (
                "human",
                "Research Topic: {topic}\nResearch Depth: {depth}\n\nCreate the structured research plan.",
            ),
        ]
    )

    chain = prompt | structured_llm

    try:
        plan: ResearchPlan = chain.invoke({"topic": topic.strip(), "depth": depth})
        logger.info(
            f"Plan created successfully: {len(plan.research_questions)} questions, "
            f"{len(plan.web_search_queries)} web queries, {len(plan.arxiv_queries)} arXiv queries."
        )
        return plan
    except Exception as e:
        logger.error(f"Planner Agent failed: {e}")
        raise