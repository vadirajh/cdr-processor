from sqlalchemy import Column, Integer, String, BigInteger
from app.database import Base

class UsageRecord(Base):
    __tablename__ = "usage_records"
    
    id = Column(Integer, primary_key=True, index=True)
    record_id = Column(Integer, nullable=False, index=True)
    mnc = Column(BigInteger, nullable=True)  # Changed to BigInteger
    bytes_used = Column(BigInteger, nullable=False)
    dmcc = Column(String, nullable=True)
    cellid = Column(BigInteger, nullable=True)  # Changed to BigInteger
    ip = Column(String, nullable=True)
