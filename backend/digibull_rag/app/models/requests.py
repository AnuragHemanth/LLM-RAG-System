from pydantic import BaseModel
from typing import Optional

class QueryRequest(BaseModel):
    question: str
    max_tokens: Optional[int] = 512
    llm_type: str  # 'company' or 'women_empowerment'

class UploadRequest(BaseModel):
    llm_type: str
