from pydantic import BaseModel

class ChatRequest(BaseModel):
    company_id: str
    message: str

class ChatResponse(BaseModel):
    company_id: str
    response: str
