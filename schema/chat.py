from typing import Annotated, Literal
from pydantic import BaseModel, Field 

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: Annotated[str, Field(min_length = 1, max_length= 4000)]

class ChatRequest(BaseModel):
    message: Annotated[str, Field(min_length=1, max_length=4000)]
    history: Annotated[list[ChatMessage], Field(max_length=12)] = Field(default_factory=list)

class ChatResponse(BaseModel):
    reply: str
    provider: Literal["ollama"]
    model: str