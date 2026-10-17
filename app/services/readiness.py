"""Dependency readiness. Failure messages stay free of connection strings."""

import logging

from sqlalchemy import text
from sqlalchemy.orm import Session, sessionmaker

logger = logging.getLogger(__name__)


def database_ready(factory: sessionmaker[Session]) -> bool:
    session = factory()
    try:
        session.execute(text("SELECT 1"))
        return True
    except Exception:
        logger.error("database readiness check failed")
        return False
    finally:
        session.close()
