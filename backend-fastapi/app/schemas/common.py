from pydantic import BaseModel, ConfigDict


class ErrorBody(BaseModel):
    timestamp: str
    status: int
    error: str
    message: str
    path: str


class APIModel(BaseModel):
    model_config = ConfigDict(extra="forbid")
