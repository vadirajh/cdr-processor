from pydantic import BaseModel
from typing import Optional

class UsageRecordBase(BaseModel):
    record_id: int
    mnc: Optional[int] = None
    bytes_used: int
    dmcc: Optional[str] = None
    cellid: Optional[int] = None
    ip: Optional[str] = None

class UsageRecordCreate(UsageRecordBase):
    pass

class UsageRecord(UsageRecordBase):
    id: int
    
    class Config:
        from_attributes = True

class UploadResponse(BaseModel):
    message: str
    records_processed: int
    records: list[UsageRecord]
