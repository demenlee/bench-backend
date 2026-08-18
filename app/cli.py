import argparse
from pathlib import Path

from app.config import get_settings
from app.database import Database


def _script_path(root: Path, backend: str) -> Path:
    names = {
        "sqlite": "schema-sqlite.sql",
        "mysql": "schema-mysql.sql",
        "postgresql": "schema-postgresql.sql",
    }
    try:
        return root / names[backend]
    except KeyError as exc:
        raise SystemExit(f"不支持的数据库：{backend}") from exc


def init_db() -> None:
    settings = get_settings()
    database = Database(settings)
    backend = database.engine.url.get_backend_name()
    script = _script_path(settings.project_root, backend).read_text(encoding="utf-8")

    if backend == "sqlite":
        raw = database.engine.raw_connection()
        try:
            raw.executescript(script)
        finally:
            raw.close()
    else:
        statements = []
        for statement in script.split(";"):
            cleaned = "\n".join(
                line for line in statement.splitlines() if not line.strip().startswith("--")
            ).strip()
            if not cleaned:
                continue
            upper = cleaned.upper()
            if upper in {"BEGIN", "COMMIT", "START TRANSACTION"}:
                continue
            statements.append(cleaned)
        with database.engine.connect() as connection:
            for statement in statements:
                connection.exec_driver_sql(statement)
            connection.commit()

    database.engine.dispose()
    print(f"数据库初始化完成：{backend}")


def main() -> None:
    parser = argparse.ArgumentParser(prog="bankbench")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("init-db", help="初始化当前 DATABASE_URL 指向的空数据库")
    args = parser.parse_args()
    if args.command == "init-db":
        init_db()


if __name__ == "__main__":
    main()
