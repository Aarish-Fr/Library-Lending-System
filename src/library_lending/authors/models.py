from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from library_lending.core.base import Base

class Author(Base):
    __tablename__ = "authors"

    id      : Mapped[int] = mapped_column(primary_key = True)
    name    : Mapped[str] = mapped_column(String(100), nullable = False)
    bio     : Mapped[str | None ] = mapped_column(Text, nullable = True)