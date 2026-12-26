from pydantic import BaseModel, ConfigDict
import uuid
from datetime import datetime


class UserRead(BaseModel):
    id: uuid.UUID
    email: str
    created_at: datetime

    model_config = ConfigDict(
        from_attributes=True
    )

