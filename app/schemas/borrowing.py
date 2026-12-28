
from datetime import datetime

from pydantic import BaseModel, ConfigDict


class BorrowRecordResponse(BaseModel):
    id: int
    user_id: int
    copy_id: int
    borrowed_at: datetime
    returned_at: datetime | None

    model_config = ConfigDict(from_attributes=True)
