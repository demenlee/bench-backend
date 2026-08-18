from collections.abc import Generator
from pathlib import Path
from typing import Any

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import Session, sessionmaker

from app.config import Settings


class Database:
    def __init__(self, settings: Settings) -> None:
        engine_options: dict[str, Any] = {"pool_pre_ping": True}
        if settings.is_sqlite:
            engine_options["connect_args"] = {"check_same_thread": False}
            self._ensure_sqlite_parent(settings.database_url)
        else:
            engine_options.update(
                pool_size=settings.db_pool_size,
                max_overflow=settings.db_max_overflow,
            )

        self.engine = create_engine(settings.database_url, **engine_options)
        if settings.is_sqlite:
            event.listen(self.engine, "connect", self._configure_sqlite)
        self.session_factory = sessionmaker(
            bind=self.engine,
            class_=Session,
            expire_on_commit=False,
        )

    @staticmethod
    def _ensure_sqlite_parent(database_url: str) -> None:
        if database_url in {"sqlite://", "sqlite:///:memory:"}:
            return
        path = database_url.removeprefix("sqlite+pysqlite:///").removeprefix("sqlite:///")
        if path and not path.startswith("file:"):
            Path(path).parent.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def _configure_sqlite(dbapi_connection: Any, _: Any) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.execute("PRAGMA journal_mode=WAL")
        cursor.execute("PRAGMA busy_timeout=5000")
        cursor.close()

    def session(self) -> Generator[Session, None, None]:
        session = self.session_factory()
        try:
            yield session
        finally:
            session.close()


def ping(engine: Engine) -> bool:
    from sqlalchemy import text

    with engine.connect() as connection:
        connection.execute(text("SELECT 1"))
    return True
