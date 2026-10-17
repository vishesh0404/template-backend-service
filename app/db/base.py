"""SQLAlchemy declarative base. Product tables belong in the product repository."""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    pass
