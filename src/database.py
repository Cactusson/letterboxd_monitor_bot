from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from src.config import settings

engine = create_engine(
    url=settings.DATABASE_URL_psycopg,
    echo=False,
)

session_factory = sessionmaker(engine)


class Base(DeclarativeBase):
    pass
