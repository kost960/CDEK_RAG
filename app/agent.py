from typing import TypedDict, Any
from langgraph.graph import StateGraph, START, END

from .config import settings
from .kb import (
    COUNTRY_FILES,
    COUNTRY_LABELS,
    detect_countries,
    detect_topics,
    is_country_specific,
    load_documents,
    select_country_lines,
)
from .llm import strict_llm_answer

DOCS = load_documents(settings.data_dir)
SESSIONS: dict[str, dict[str, Any]] = {}


class AgentState(TypedDict, total=False):
    message: str
    session_id: str
    countries: list[str]
    country: str | None
    topics: set[str]
    need_clarification: bool
    retrieved: list[dict[str, str]]
    answer: str


def _session(session_id: str) -> dict[str, Any]:
    return SESSIONS.setdefault(session_id, {"country": None, "history": []})


def extract_context(state: AgentState) -> AgentState:
    message = state["message"]
    session = _session(state["session_id"])
    countries = detect_countries(message)
    country = countries[0] if len(countries) == 1 else session.get("country")
    if len(countries) == 1:
        session["country"] = country
    return {**state, "countries": countries, "country": country, "topics": detect_topics(message)}


def retrieve(state: AgentState) -> AgentState:
    message = state["message"]
    topics = state.get("topics", set())
    countries = state.get("countries", [])
    country = state.get("country")

    if is_country_specific(message) and not countries and not country:
        return {**state, "need_clarification": True, "retrieved": []}

    selected = []
    if "country" in topics:
        target_countries = countries if len(countries) > 1 else [country]
        for target in target_countries:
            filename = COUNTRY_FILES.get(target or "")
            doc = next((d for d in DOCS if d.file == filename), None)
            if doc:
                selected.append({"file": doc.file, "text": select_country_lines(message, doc)})
    else:
        for doc in DOCS:
            if doc.tags & topics:
                selected.append({"file": doc.file, "text": doc.text})

    return {**state, "need_clarification": False, "retrieved": selected}


def answer(state: AgentState) -> AgentState:
    session = _session(state["session_id"])
    if state.get("need_clarification"):
        result = "Уточните, пожалуйста, страну: Германия (Берлин) или Франция (Париж)?"
    elif not state.get("retrieved"):
        result = "В базе знаний нет такой информации."
    else:
        context = "\n\n".join(f"Источник: {item['file']}\n{item['text']}" for item in state["retrieved"])
        llm_answer = strict_llm_answer(state["message"], context)
        if llm_answer:
            result = llm_answer
        else:
            lines = []
            for item in state["retrieved"]:
                lines.append(item["text"])
            result = "\n".join(lines)

    session["history"].append({"user": state["message"], "assistant": result})
    return {**state, "answer": result}


def build_graph():
    graph = StateGraph(AgentState)
    graph.add_node("extract_context", extract_context)
    graph.add_node("retrieve", retrieve)
    graph.add_node("generate_answer", answer)
    graph.add_edge(START, "extract_context")
    graph.add_edge("extract_context", "retrieve")
    graph.add_edge("retrieve", "generate_answer")
    graph.add_edge("generate_answer", END)
    return graph.compile()


agent_graph = build_graph()


def run_chat(message: str, session_id: str) -> dict[str, Any]:
    state = agent_graph.invoke({"message": message, "session_id": session_id})
    return {
        "answer": state["answer"],
        "session_id": session_id,
        "need_clarification": bool(state.get("need_clarification")),
        "sources": state.get("retrieved", []),
    }
