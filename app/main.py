from fastapi import FastAPI
from .agent import run_chat
from .schemas import ChatRequest, ChatResponse

app = FastAPI(
    title="CdekStart Contextual RAG Agent",
    description="Контекстный RAG-бот по правилам международной стажировки CdekStart.",
    version="1.0.0",
)


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
def chat(payload: ChatRequest):
    return run_chat(payload.message, payload.session_id)
