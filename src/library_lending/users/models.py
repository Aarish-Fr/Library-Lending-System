from datetime import datetime
from sqlalchemy import String, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column

from library_lending.core.base import Base

class User(Base):
    __tablename__ = "users"

    id                  : Mapped[int] = mapped_column(primary_key = True)
    email               : Mapped[str] = mapped_column(String(255), unique = True, nullable = False)
    hashed_password     : Mapped[str] = mapped_column(String(255), nullable = False)
    created_at          : Mapped[datetime] = mapped_column(
        DateTime(timezone=True),    # ensures that the column is timestamp with timezone
        server_default=func.now(),  # tells postgres to automatically fill in the current timestamp when a new row gets added
        nullable=False    
    )