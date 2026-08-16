from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from datetime import datetime
from app.database.database import Base


class History(Base):
    __tablename__ = "history"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    cover_image = Column(String, nullable=True)
    secret_image = Column(String, nullable=True)
    stego_image = Column(String, nullable=True)
    decoded_image = Column(String, nullable=True)
    selected_resolution = Column(String, nullable=False, default="128x128")
    processing_time = Column(Float, nullable=False, default=0.0)
    status = Column(String, nullable=False, default="success")
    type = Column(String, nullable=False, default="encode")
    source_encode_id = Column(String, nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
