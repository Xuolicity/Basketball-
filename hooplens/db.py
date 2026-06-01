from contextlib import contextmanager
from typing import Iterator

from sqlalchemy import create_engine, text
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from hooplens.config import get_settings


class Base(DeclarativeBase):
    pass


def build_engine():
    settings = get_settings()
    connect_args = {}
    if settings.database_url.startswith("sqlite"):
        connect_args["check_same_thread"] = False
    return create_engine(settings.database_url, connect_args=connect_args, future=True)


engine = build_engine()
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)


def init_db() -> None:
    from hooplens import models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    migrate_db()


def migrate_db() -> None:
    if engine.dialect.name != "sqlite":
        return

    player_columns = {
        "school": "VARCHAR(160)",
        "last_affiliation": "VARCHAR(200)",
        "jersey": "VARCHAR(12)",
        "roster_status": "VARCHAR(24)",
        "season_exp": "INTEGER",
        "from_year": "INTEGER",
        "to_year": "INTEGER",
        "draft_year": "VARCHAR(20)",
        "draft_round": "VARCHAR(20)",
        "draft_number": "VARCHAR(20)",
        "player_slug": "VARCHAR(120)",
        "player_code": "VARCHAR(120)",
    }
    with engine.begin() as connection:
        existing = {
            row[1]
            for row in connection.execute(text("PRAGMA table_info(players)")).fetchall()
        }
        for column, column_type in player_columns.items():
            if column not in existing:
                connection.execute(text(f"ALTER TABLE players ADD COLUMN {column} {column_type}"))

        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_draft_anthro_player ON draft_combine_anthro (nba_player_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_draft_anthro_season ON draft_combine_anthro (season_year)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_player_stat_summary_scope_season ON player_stat_summaries (scope, season_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_player_stat_summary_team ON player_stat_summaries (nba_team_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_player_season_stats_player ON player_season_stats (nba_player_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_player_season_stats_season ON player_season_stats (season_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_team_stat_summary_team ON team_stat_summaries (nba_team_id)"))
        connection.execute(text("CREATE INDEX IF NOT EXISTS ix_team_stat_summary_season ON team_stat_summaries (season_id, season_type)"))


@contextmanager
def session_scope() -> Iterator[Session]:
    session = SessionLocal()
    try:
        yield session
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()
