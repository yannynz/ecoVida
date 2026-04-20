from __future__ import annotations

from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
import os
import sqlite3
from urllib.parse import urlparse


ROOT = Path(__file__).resolve().parents[3]
DEFAULT_SQLITE_PATH = ROOT / "storage" / "ecovida.db"
MIGRATIONS_DIR = ROOT / "backend" / "migrations" / "versions"
MIGRATION_TABLE = "schema_migrations"


@dataclass(frozen=True, slots=True)
class DatabaseSettings:
    url: str
    dialect: str
    driver: str

    @property
    def supports_runtime_connections(self) -> bool:
        return self.dialect == "sqlite"


def default_database_url() -> str:
    return f"sqlite:///{DEFAULT_SQLITE_PATH}"


def resolve_database_url(env: dict[str, str] | None = None) -> str:
    source = os.environ if env is None else env
    return source.get("DATABASE_URL", default_database_url())


def parse_database_url(database_url: str | None = None) -> DatabaseSettings:
    url = database_url or resolve_database_url()
    parsed = urlparse(url)
    scheme = parsed.scheme.lower()

    if scheme == "sqlite":
        return DatabaseSettings(url=url, dialect="sqlite", driver="sqlite3")

    if scheme.startswith("postgresql"):
        driver = "psycopg" if "psycopg" in scheme else "postgresql"
        return DatabaseSettings(url=url, dialect="postgresql", driver=driver)

    raise ValueError(f"Dialeto de banco nao suportado: {url}")


def sqlite_path_from_url(database_url: str | None = None) -> Path:
    settings = parse_database_url(database_url)
    if settings.dialect != "sqlite":
        raise ValueError("A URL informada nao aponta para um banco SQLite.")

    path = settings.url.removeprefix("sqlite:///")
    return Path(path)


def migration_files(migrations_dir: Path = MIGRATIONS_DIR) -> tuple[Path, ...]:
    if not migrations_dir.exists():
        return ()
    return tuple(sorted(path for path in migrations_dir.glob("*.sql") if path.is_file()))


def connect_sqlite(database_url: str | None = None) -> sqlite3.Connection:
    sqlite_path = sqlite_path_from_url(database_url)
    sqlite_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(sqlite_path)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def ensure_migration_table(connection: sqlite3.Connection) -> None:
    connection.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {MIGRATION_TABLE} (
            name TEXT PRIMARY KEY,
            applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    connection.commit()


def applied_migrations(connection: sqlite3.Connection) -> set[str]:
    ensure_migration_table(connection)
    rows = connection.execute(f"SELECT name FROM {MIGRATION_TABLE}").fetchall()
    return {row["name"] for row in rows}


def apply_migrations(
    connection: sqlite3.Connection,
    migrations_dir: Path = MIGRATIONS_DIR,
) -> list[str]:
    ensure_migration_table(connection)
    already_applied = applied_migrations(connection)
    applied_now: list[str] = []

    for migration_path in migration_files(migrations_dir):
        if migration_path.name in already_applied:
            continue

        script = migration_path.read_text(encoding="utf-8")
        connection.executescript(script)
        connection.execute(
            f"INSERT INTO {MIGRATION_TABLE} (name) VALUES (?)",
            (migration_path.name,),
        )
        connection.commit()
        applied_now.append(migration_path.name)

    return applied_now


def bootstrap_database(database_url: str | None = None) -> list[str]:
    settings = parse_database_url(database_url)
    if not settings.supports_runtime_connections:
        raise RuntimeError(
            "A URL de PostgreSQL foi reconhecida, mas o runtime atual ainda nao "
            "possui driver/migrator instalados. Use SQLite para os testes locais "
            "da fase 2 e conecte PostgreSQL na etapa de Compose."
        )

    with open_connection(settings.url) as connection:
        return apply_migrations(connection)


def list_tables(connection: sqlite3.Connection) -> list[str]:
    rows = connection.execute(
        """
        SELECT name
        FROM sqlite_master
        WHERE type = 'table'
          AND name NOT LIKE 'sqlite_%'
        ORDER BY name
        """
    ).fetchall()
    return [row["name"] for row in rows]


def table_columns(connection: sqlite3.Connection, table_name: str) -> tuple[str, ...]:
    rows = connection.execute(f"PRAGMA table_info({table_name})").fetchall()
    return tuple(row["name"] for row in rows)


@contextmanager
def open_connection(database_url: str | None = None):
    connection = connect_sqlite(database_url)
    try:
        yield connection
    finally:
        connection.close()
