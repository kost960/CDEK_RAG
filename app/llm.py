from langchain_core.messages import HumanMessage, SystemMessage
from .config import settings


def get_llm():
    provider = settings.llm_provider.lower().strip()
    if provider == "openai":
        if not settings.openai_api_key:
            return None
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=settings.openai_model, temperature=0, api_key=settings.openai_api_key)
    if provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=settings.ollama_model, base_url=settings.ollama_base_url, temperature=0)
    return None


def strict_llm_answer(question: str, context: str) -> str | None:
    llm = get_llm()
    if llm is None:
        return None
    system = (
        "Ты консультант по программе CdekStart. Отвечай только по КОНТЕКСТУ. "
        "Если ответа нет в контексте, скажи: 'В базе знаний нет такой информации.' "
        "Не добавляй внешние факты и предположения. Ответ на русском."
    )
    response = llm.invoke([
        SystemMessage(content=system),
        HumanMessage(content=f"КОНТЕКСТ:\n{context}\n\nВОПРОС:\n{question}"),
    ])
    return str(response.content).strip()
