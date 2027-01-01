from typing import Annotated, Literal
from pydantic import BaseModel, Field 
from schema.user_input import Student_info

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: Annotated[str, Field(min_length = 1, max_length= 4000)]

class IntentDecision(BaseModel):
    category: Literal[
        "health_education",
        "prediction_explanation",
        "out_of_scope",
        "needs_clarification",
        "urgent_support",
    ]

class PredictionContext(BaseModel):
    input_data: Student_info
    score: Annotated[int, Field(ge=0, le=100)]
    label: Literal["Low Risk", "Moderate Risk", "High Risk"]
    summary: Annotated[str, Field(max_length=1000)]
    model_version: Annotated[str, Field(min_length=1, max_length=40)]

class ChatRequest(BaseModel):
    message: Annotated[str, Field(min_length=1, max_length=4000)]
    history: Annotated[list[ChatMessage], Field(max_length=12)] = Field(default_factory=list)
    prediction_context: PredictionContext | None = None

class ChatResponse(BaseModel):
    reply: str
    provider: Literal["ollama"]
    model: str
