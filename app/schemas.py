from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, examples=["Какая стипендия?"])
    session_id: str = Field("default", examples=["demo-user-1"])


class Source(BaseModel):
    file: str
    text: str


class ChatResponse(BaseModel):
    answer: str
    session_id: str
    need_clarification: bool = False
    sources: list[Source] = []
