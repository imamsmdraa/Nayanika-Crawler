from pydantic import BaseModel


class BatchResponse(BaseModel):
    id: int
    batch_number: int
    status: str
    total_urls: int
