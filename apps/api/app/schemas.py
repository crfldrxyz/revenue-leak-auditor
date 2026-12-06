from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict, Field
class OrganizationCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120, strip_whitespace=True)
    currency: str = Field(default="USD", pattern=r"^[A-Z]{3}$")
class OrganizationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    currency: str
    role: str
    created_at: datetime
class OrganizationList(BaseModel):
    items: list[OrganizationRead]
