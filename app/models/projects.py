
import uuid
from datetime import datetime

from sqlalchemy import DateTime, String, func
from sqlalchemy.orm import Mapper, mapped_column

from app.db.base import Base


class Project(Base):
    __tablename__ = "projects"

    id: Mapper[uuid.UUID] = mapped_column(primary_key= True, default= uuid.uuid4)
    name: Mapper[uuid.UUID] = mapped_column(String(100), unique= True)
    webhook_url: Mapper[str | None] = mapped_column(String(2048))
    created_at: Mapper[datetime] = mapped_column(
        DateTime(timezone=True), server_default= func.now()
    )