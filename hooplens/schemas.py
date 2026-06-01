from datetime import date, datetime
from typing import Optional

from pydantic import BaseModel, Field
from pydantic import ConfigDict


class AliasOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    alias: str
    language: str
    alias_type: str


class AliasUpdate(BaseModel):
    alias: str
    language: str = "zh"
    alias_type: str = "common"


class TeamOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    nba_team_id: int
    abbreviation: str
    full_name: str
    chinese_name: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    nickname: Optional[str] = None
    year_founded: Optional[int] = None
    conference: Optional[str] = None
    division: Optional[str] = None
    is_active: bool = True
    aliases: list[AliasOut] = Field(default_factory=list)


class TeamCreate(BaseModel):
    nba_team_id: int
    full_name: str
    abbreviation: str
    nickname: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    year_founded: Optional[int] = None
    chinese_name: Optional[str] = None
    conference: Optional[str] = None
    division: Optional[str] = None
    is_active: bool = True
    aliases: Optional[list[AliasUpdate]] = None


class TeamUpdate(BaseModel):
    nba_team_id: Optional[int] = None
    full_name: Optional[str] = None
    abbreviation: Optional[str] = None
    nickname: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    year_founded: Optional[int] = None
    chinese_name: Optional[str] = None
    conference: Optional[str] = None
    division: Optional[str] = None
    is_active: Optional[bool] = None
    aliases: Optional[list[AliasUpdate]] = None


class PlayerOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    nba_player_id: int
    full_name: str
    chinese_name: Optional[str] = None
    is_active: bool
    position: Optional[str] = None
    height: Optional[str] = None
    weight: Optional[str] = None
    birth_date: Optional[date] = None
    country: Optional[str] = None
    school: Optional[str] = None
    jersey: Optional[str] = None
    roster_status: Optional[str] = None
    season_exp: Optional[int] = None
    from_year: Optional[int] = None
    to_year: Optional[int] = None
    draft_year: Optional[str] = None
    draft_round: Optional[str] = None
    draft_number: Optional[str] = None
    player_slug: Optional[str] = None
    player_code: Optional[str] = None
    aliases: list[AliasOut] = Field(default_factory=list)


class PlayerStatOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    scope: Optional[str] = None
    season_id: Optional[str] = None
    season_type: Optional[str] = None
    nba_player_id: int
    player_name: Optional[str] = None
    nba_team_id: Optional[int] = None
    team_abbreviation: Optional[str] = None
    age: Optional[float] = None
    gp: Optional[int] = None
    min: Optional[float] = None
    pts: Optional[float] = None
    reb: Optional[float] = None
    ast: Optional[float] = None
    stl: Optional[float] = None
    blk: Optional[float] = None
    tov: Optional[float] = None
    fg_pct: Optional[float] = None
    fg3_pct: Optional[float] = None
    ft_pct: Optional[float] = None
    ts_pct: Optional[float] = None
    usg_pct: Optional[float] = None
    pie: Optional[float] = None
    per: Optional[float] = None


class PlayerSeasonStatOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    season_id: str
    season_type: str
    nba_player_id: int
    nba_team_id: Optional[int] = None
    team_abbreviation: Optional[str] = None
    age: Optional[float] = None
    gp: Optional[int] = None
    gs: Optional[int] = None
    min: Optional[float] = None
    pts: Optional[float] = None
    reb: Optional[float] = None
    ast: Optional[float] = None
    stl: Optional[float] = None
    blk: Optional[float] = None
    tov: Optional[float] = None
    fg_pct: Optional[float] = None
    fg3_pct: Optional[float] = None
    ft_pct: Optional[float] = None
    ts_pct: Optional[float] = None
    usg_pct: Optional[float] = None
    pie: Optional[float] = None
    per: Optional[float] = None


class PlayerStatBundleOut(BaseModel):
    selected: Optional[PlayerStatOut] = None
    career: Optional[PlayerStatOut] = None
    seasons: list[PlayerSeasonStatOut] = Field(default_factory=list)


class TeamStatOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    season_id: str
    season_type: str
    nba_team_id: int
    team_name: Optional[str] = None
    team_abbreviation: Optional[str] = None
    gp: Optional[int] = None
    w: Optional[int] = None
    l: Optional[int] = None
    w_pct: Optional[float] = None
    min: Optional[float] = None
    pts: Optional[float] = None
    reb: Optional[float] = None
    ast: Optional[float] = None
    blk: Optional[float] = None
    fg_pct: Optional[float] = None
    fg3_pct: Optional[float] = None
    ft_pct: Optional[float] = None
    off_rating: Optional[float] = None
    def_rating: Optional[float] = None
    net_rating: Optional[float] = None
    ast_pct: Optional[float] = None
    ast_ratio: Optional[float] = None
    oreb_pct: Optional[float] = None
    dreb_pct: Optional[float] = None
    reb_pct: Optional[float] = None
    tm_tov_pct: Optional[float] = None
    efg_pct: Optional[float] = None
    ts_pct: Optional[float] = None
    pace: Optional[float] = None
    pie: Optional[float] = None


class AdminPlayerOut(PlayerOut):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    last_affiliation: Optional[str] = None
    current_team_nba_id: Optional[int] = None
    current_team_abbreviation: Optional[str] = None
    current_team_name: Optional[str] = None
    selected_stats: Optional[PlayerStatOut] = None


class DraftCombineAnthroOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    season_year: str
    nba_player_id: int
    player_name: Optional[str] = None
    position: Optional[str] = None
    height_wo_shoes: Optional[float] = None
    height_wo_shoes_ft_in: Optional[str] = None
    height_w_shoes: Optional[float] = None
    height_w_shoes_ft_in: Optional[str] = None
    weight: Optional[float] = None
    wingspan: Optional[float] = None
    wingspan_ft_in: Optional[str] = None
    standing_reach: Optional[float] = None
    standing_reach_ft_in: Optional[str] = None
    body_fat_pct: Optional[float] = None
    hand_length: Optional[float] = None
    hand_width: Optional[float] = None


class PlayerUpdate(BaseModel):
    full_name: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    chinese_name: Optional[str] = None
    is_active: Optional[bool] = None
    current_team_nba_id: Optional[int] = None
    position: Optional[str] = None
    height: Optional[str] = None
    weight: Optional[str] = None
    birth_date: Optional[date] = None
    country: Optional[str] = None
    school: Optional[str] = None
    last_affiliation: Optional[str] = None
    jersey: Optional[str] = None
    roster_status: Optional[str] = None
    season_exp: Optional[int] = None
    from_year: Optional[int] = None
    to_year: Optional[int] = None
    draft_year: Optional[str] = None
    draft_round: Optional[str] = None
    draft_number: Optional[str] = None
    player_slug: Optional[str] = None
    player_code: Optional[str] = None
    aliases: Optional[list[AliasUpdate]] = None


class SyncRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    job_name: str
    status: str
    started_at: datetime
    finished_at: Optional[datetime] = None
    rows_upserted: int
    message: Optional[str] = None


class DataSummaryOut(BaseModel):
    teams: int
    team_aliases: int
    players: int
    active_players: int
    player_aliases: int
    latest_sync_runs: list[SyncRunOut] = Field(default_factory=list)
