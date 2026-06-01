from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from hooplens.db import Base


class Team(Base):
    __tablename__ = "teams"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nba_team_id: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    abbreviation: Mapped[str] = mapped_column(String(8), unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    nickname: Mapped[Optional[str]] = mapped_column(String(80))
    city: Mapped[Optional[str]] = mapped_column(String(80))
    state: Mapped[Optional[str]] = mapped_column(String(80))
    year_founded: Mapped[Optional[int]] = mapped_column(Integer)
    chinese_name: Mapped[Optional[str]] = mapped_column(String(80), index=True)
    conference: Mapped[Optional[str]] = mapped_column(String(20))
    division: Mapped[Optional[str]] = mapped_column(String(40))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    source: Mapped[str] = mapped_column(String(40), default="nba_api", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    aliases: Mapped[list["TeamAlias"]] = relationship(
        back_populates="team",
        cascade="all, delete-orphan",
    )


class TeamAlias(Base):
    __tablename__ = "team_aliases"
    __table_args__ = (UniqueConstraint("team_id", "alias", name="uq_team_alias"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    team_id: Mapped[int] = mapped_column(ForeignKey("teams.id"), nullable=False, index=True)
    alias: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)
    alias_type: Mapped[str] = mapped_column(String(32), default="common", nullable=False)

    team: Mapped[Team] = relationship(back_populates="aliases")


class Player(Base):
    __tablename__ = "players"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    nba_player_id: Mapped[int] = mapped_column(Integer, unique=True, index=True, nullable=False)
    full_name: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(80))
    last_name: Mapped[Optional[str]] = mapped_column(String(80))
    chinese_name: Mapped[Optional[str]] = mapped_column(String(80), index=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    current_team_id: Mapped[Optional[int]] = mapped_column(ForeignKey("teams.id"), nullable=True)
    position: Mapped[Optional[str]] = mapped_column(String(20))
    height: Mapped[Optional[str]] = mapped_column(String(20))
    weight: Mapped[Optional[str]] = mapped_column(String(20))
    birth_date: Mapped[Optional[Date]] = mapped_column(Date)
    country: Mapped[Optional[str]] = mapped_column(String(80))
    school: Mapped[Optional[str]] = mapped_column(String(160))
    last_affiliation: Mapped[Optional[str]] = mapped_column(String(200))
    jersey: Mapped[Optional[str]] = mapped_column(String(12))
    roster_status: Mapped[Optional[str]] = mapped_column(String(24))
    season_exp: Mapped[Optional[int]] = mapped_column(Integer)
    from_year: Mapped[Optional[int]] = mapped_column(Integer)
    to_year: Mapped[Optional[int]] = mapped_column(Integer)
    draft_year: Mapped[Optional[str]] = mapped_column(String(20))
    draft_round: Mapped[Optional[str]] = mapped_column(String(20))
    draft_number: Mapped[Optional[str]] = mapped_column(String(20))
    player_slug: Mapped[Optional[str]] = mapped_column(String(120))
    player_code: Mapped[Optional[str]] = mapped_column(String(120))
    source: Mapped[str] = mapped_column(String(40), default="nba_api", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    current_team: Mapped[Optional[Team]] = relationship()
    aliases: Mapped[list["PlayerAlias"]] = relationship(
        back_populates="player",
        cascade="all, delete-orphan",
    )


class PlayerAlias(Base):
    __tablename__ = "player_aliases"
    __table_args__ = (UniqueConstraint("player_id", "alias", name="uq_player_alias"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    player_id: Mapped[int] = mapped_column(ForeignKey("players.id"), nullable=False, index=True)
    alias: Mapped[str] = mapped_column(String(120), nullable=False, index=True)
    language: Mapped[str] = mapped_column(String(16), default="en", nullable=False)
    alias_type: Mapped[str] = mapped_column(String(32), default="common", nullable=False)

    player: Mapped[Player] = relationship(back_populates="aliases")


class DraftCombineAnthro(Base):
    __tablename__ = "draft_combine_anthro"
    __table_args__ = (UniqueConstraint("season_year", "nba_player_id", name="uq_draft_anthro_season_player"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    season_year: Mapped[str] = mapped_column(String(12), nullable=False, index=True)
    nba_player_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    player_id: Mapped[Optional[int]] = mapped_column(ForeignKey("players.id"), nullable=True, index=True)
    temp_player_id: Mapped[Optional[str]] = mapped_column(String(40))
    first_name: Mapped[Optional[str]] = mapped_column(String(80))
    last_name: Mapped[Optional[str]] = mapped_column(String(80))
    player_name: Mapped[Optional[str]] = mapped_column(String(120), index=True)
    position: Mapped[Optional[str]] = mapped_column(String(20))
    height_wo_shoes: Mapped[Optional[float]] = mapped_column(Float)
    height_wo_shoes_ft_in: Mapped[Optional[str]] = mapped_column(String(40))
    height_w_shoes: Mapped[Optional[float]] = mapped_column(Float)
    height_w_shoes_ft_in: Mapped[Optional[str]] = mapped_column(String(40))
    weight: Mapped[Optional[float]] = mapped_column(Float)
    wingspan: Mapped[Optional[float]] = mapped_column(Float)
    wingspan_ft_in: Mapped[Optional[str]] = mapped_column(String(40))
    standing_reach: Mapped[Optional[float]] = mapped_column(Float)
    standing_reach_ft_in: Mapped[Optional[str]] = mapped_column(String(40))
    body_fat_pct: Mapped[Optional[float]] = mapped_column(Float)
    hand_length: Mapped[Optional[float]] = mapped_column(Float)
    hand_width: Mapped[Optional[float]] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(40), default="nba_api", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    player: Mapped[Optional[Player]] = relationship()


class PlayerStatSummary(Base):
    __tablename__ = "player_stat_summaries"
    __table_args__ = (
        UniqueConstraint("scope", "season_id", "season_type", "nba_player_id", name="uq_player_stat_summary"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    scope: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    season_id: Mapped[str] = mapped_column(String(12), nullable=False, index=True)
    season_type: Mapped[str] = mapped_column(String(32), default="Regular Season", nullable=False)
    nba_player_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    player_id: Mapped[Optional[int]] = mapped_column(ForeignKey("players.id"), nullable=True, index=True)
    player_name: Mapped[Optional[str]] = mapped_column(String(120), index=True)
    nba_team_id: Mapped[Optional[int]] = mapped_column(Integer, index=True)
    team_abbreviation: Mapped[Optional[str]] = mapped_column(String(8), index=True)
    age: Mapped[Optional[float]] = mapped_column(Float)
    gp: Mapped[Optional[int]] = mapped_column(Integer)
    min: Mapped[Optional[float]] = mapped_column(Float)
    pts: Mapped[Optional[float]] = mapped_column(Float)
    reb: Mapped[Optional[float]] = mapped_column(Float)
    ast: Mapped[Optional[float]] = mapped_column(Float)
    stl: Mapped[Optional[float]] = mapped_column(Float)
    blk: Mapped[Optional[float]] = mapped_column(Float)
    tov: Mapped[Optional[float]] = mapped_column(Float)
    fg_pct: Mapped[Optional[float]] = mapped_column(Float)
    fg3_pct: Mapped[Optional[float]] = mapped_column(Float)
    ft_pct: Mapped[Optional[float]] = mapped_column(Float)
    ts_pct: Mapped[Optional[float]] = mapped_column(Float)
    usg_pct: Mapped[Optional[float]] = mapped_column(Float)
    pie: Mapped[Optional[float]] = mapped_column(Float)
    per: Mapped[Optional[float]] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(40), default="nba_api", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    player: Mapped[Optional[Player]] = relationship()


class PlayerSeasonStat(Base):
    __tablename__ = "player_season_stats"
    __table_args__ = (
        UniqueConstraint("season_id", "season_type", "nba_player_id", "team_abbreviation", name="uq_player_season_stat"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    season_id: Mapped[str] = mapped_column(String(12), nullable=False, index=True)
    season_type: Mapped[str] = mapped_column(String(32), default="Regular Season", nullable=False)
    nba_player_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    player_id: Mapped[Optional[int]] = mapped_column(ForeignKey("players.id"), nullable=True, index=True)
    nba_team_id: Mapped[Optional[int]] = mapped_column(Integer, index=True)
    team_abbreviation: Mapped[Optional[str]] = mapped_column(String(8), index=True)
    age: Mapped[Optional[float]] = mapped_column(Float)
    gp: Mapped[Optional[int]] = mapped_column(Integer)
    gs: Mapped[Optional[int]] = mapped_column(Integer)
    min: Mapped[Optional[float]] = mapped_column(Float)
    pts: Mapped[Optional[float]] = mapped_column(Float)
    reb: Mapped[Optional[float]] = mapped_column(Float)
    ast: Mapped[Optional[float]] = mapped_column(Float)
    stl: Mapped[Optional[float]] = mapped_column(Float)
    blk: Mapped[Optional[float]] = mapped_column(Float)
    tov: Mapped[Optional[float]] = mapped_column(Float)
    fg_pct: Mapped[Optional[float]] = mapped_column(Float)
    fg3_pct: Mapped[Optional[float]] = mapped_column(Float)
    ft_pct: Mapped[Optional[float]] = mapped_column(Float)
    ts_pct: Mapped[Optional[float]] = mapped_column(Float)
    usg_pct: Mapped[Optional[float]] = mapped_column(Float)
    pie: Mapped[Optional[float]] = mapped_column(Float)
    per: Mapped[Optional[float]] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(40), default="nba_api", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    player: Mapped[Optional[Player]] = relationship()


class TeamStatSummary(Base):
    __tablename__ = "team_stat_summaries"
    __table_args__ = (
        UniqueConstraint("season_id", "season_type", "nba_team_id", name="uq_team_stat_summary"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    season_id: Mapped[str] = mapped_column(String(12), nullable=False, index=True)
    season_type: Mapped[str] = mapped_column(String(32), default="Regular Season", nullable=False)
    nba_team_id: Mapped[int] = mapped_column(Integer, index=True, nullable=False)
    team_id: Mapped[Optional[int]] = mapped_column(ForeignKey("teams.id"), nullable=True, index=True)
    team_name: Mapped[Optional[str]] = mapped_column(String(120), index=True)
    team_abbreviation: Mapped[Optional[str]] = mapped_column(String(8), index=True)
    gp: Mapped[Optional[int]] = mapped_column(Integer)
    w: Mapped[Optional[int]] = mapped_column(Integer)
    l: Mapped[Optional[int]] = mapped_column(Integer)
    w_pct: Mapped[Optional[float]] = mapped_column(Float)
    min: Mapped[Optional[float]] = mapped_column(Float)
    pts: Mapped[Optional[float]] = mapped_column(Float)
    reb: Mapped[Optional[float]] = mapped_column(Float)
    ast: Mapped[Optional[float]] = mapped_column(Float)
    blk: Mapped[Optional[float]] = mapped_column(Float)
    fg_pct: Mapped[Optional[float]] = mapped_column(Float)
    fg3_pct: Mapped[Optional[float]] = mapped_column(Float)
    ft_pct: Mapped[Optional[float]] = mapped_column(Float)
    off_rating: Mapped[Optional[float]] = mapped_column(Float)
    def_rating: Mapped[Optional[float]] = mapped_column(Float)
    net_rating: Mapped[Optional[float]] = mapped_column(Float)
    ast_pct: Mapped[Optional[float]] = mapped_column(Float)
    ast_ratio: Mapped[Optional[float]] = mapped_column(Float)
    oreb_pct: Mapped[Optional[float]] = mapped_column(Float)
    dreb_pct: Mapped[Optional[float]] = mapped_column(Float)
    reb_pct: Mapped[Optional[float]] = mapped_column(Float)
    tm_tov_pct: Mapped[Optional[float]] = mapped_column(Float)
    efg_pct: Mapped[Optional[float]] = mapped_column(Float)
    ts_pct: Mapped[Optional[float]] = mapped_column(Float)
    pace: Mapped[Optional[float]] = mapped_column(Float)
    pie: Mapped[Optional[float]] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(40), default="nba_api", nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    team: Mapped[Optional[Team]] = relationship()


class SyncRun(Base):
    __tablename__ = "sync_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    job_name: Mapped[str] = mapped_column(String(80), nullable=False, index=True)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    finished_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    rows_upserted: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    message: Mapped[Optional[str]] = mapped_column(Text)
