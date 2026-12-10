
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Interval, func

from apps.database import Base


class LoginHistory(Base):
    __tablename__ = "login_history"

    login_id = Column(Integer, primary_key=True)
    user_id = Column(
    Integer,
    ForeignKey("users.user_id", ondelete="CASCADE"),
    nullable=False,
)
    
    login_time = Column(DateTime, server_default=func.now())
    logout_time = Column(DateTime)
    ip_address = Column(String(50))
    device = Column(String(100))
    browser = Column(String(100))
    login_status = Column(String(20), server_default="Success")
    session_duration = Column(Interval)
    created_at = Column(DateTime, server_default=func.now())
