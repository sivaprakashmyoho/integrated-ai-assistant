from pydantic import BaseModel, Field
from typing import Optional


class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    chunks_created: int


class DocumentInfo(BaseModel):
    document_id: str
    filename: str
    chunks_created: int


class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1)
    session_id: str = Field(..., min_length=1)


class SourceInfo(BaseModel):
    filename: str
    page: Optional[int] = None


class ChatResponse(BaseModel):
    answer: str
    sources: list[SourceInfo]
    session_id: str