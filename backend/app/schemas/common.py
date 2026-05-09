from pydantic import BaseModel, ConfigDict


class MessageResponse(BaseModel):
    message: str


class PaginationMeta(BaseModel):
    total: int
    limit: int
    offset: int


class PaginatedResponse(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)

    meta: PaginationMeta

