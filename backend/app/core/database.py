import logging
import time

from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker
from sqlalchemy.ext.declarative import declarative_base

from app.core.config import settings

logger = logging.getLogger("neuroguardian.db")

_url = settings.DATABASE_URL
_is_sqlite = _url.startswith("sqlite")
_engine_kwargs = {"pool_pre_ping": True}
if not _is_sqlite:
    _engine_kwargs.update(pool_size=10, max_overflow=20, pool_recycle=3600)
else:
    _engine_kwargs["connect_args"] = {"check_same_thread": False}

engine = create_engine(_url, **_engine_kwargs)


def _before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    conn.info.setdefault("query_start_time", []).append(time.monotonic())


def _after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    total = time.monotonic() - conn.info["query_start_time"].pop()
    total_ms = round(total * 1000, 2)
    if total_ms > settings.SLOW_QUERY_MS:
        query_type = statement.split()[0] if statement else "unknown"
        logger.warning(
            "slow_query",
            extra={
                "event": "slow_query",
                "duration_ms": total_ms,
                "threshold_ms": settings.SLOW_QUERY_MS,
                "query_type": query_type,
                "query_length": len(statement),
            },
        )


event.listen(engine, "before_cursor_execute", _before_cursor_execute)
event.listen(engine, "after_cursor_execute", _after_cursor_execute)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
