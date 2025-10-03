from pydantic import BaseModel
from typing import List

class UploadResponse(BaseModel):
    filename: str
    message: str
    chunks_created: int
    status: str
    llm_type: str

class QueryResponse(BaseModel):
    answer: str
    sources: List[str]
    blocked: bool
    status: str
    llm_type: str
