
import uuid
from datetime import datetime

from pydantic import BaseModel


class UserResponse(BaseModel):
    id: uuid.UUID
    name: str
    role: str
    email: str
    created_at: datetime