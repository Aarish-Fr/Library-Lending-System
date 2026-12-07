from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from library_lending.core.config import settings

engine = create_engine(
    settings.database_url,
    echo=settings.echo_sql
)

SessionFactory = sessionmaker(
    autoflush            = False,
    bind                = engine,
    expire_on_commit    = False
)

