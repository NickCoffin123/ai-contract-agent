from pydantic import BaseModel

class AgentResponse(BaseModel):
    success: bool
    answer: str
    error: str | None = None