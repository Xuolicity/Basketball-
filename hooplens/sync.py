from datetime import date, datetime
from math import isnan
from time import sleep
from typing import Iterable, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from hooplens.models import (
    DraftCombineAnthro,
    Player,
    PlayerAlias,
    PlayerSeasonStat,
    PlayerStatSummary,
    SyncRun,
    Team,
    TeamAlias,
    TeamStatSummary,
)
from hooplens.team_metadata import TEAM_CHINESE_NAMES, TEAM_SHORT_ALIASES


def _sync_run(session: Session, job_name: str) -> SyncRun:
    run = SyncRun(job_name=job_name, status="running", started_at=datetime.utcnow())
    session.add(run)
    session.flush()
    return run


def _finish_sync_run(session: Session, run: SyncRun, status: str, rows: int, message: str = "") -> None:
    run.status = status
    run.finished_at = datetime.utcnow()
    run.rows_upserted = rows
    run.message = message
    session.add(run)


def _ensure_team_alias(session: Session, team: Team, alias: str, language: str, alias_type: str) -> None:
    if not alias:
        return
    existing = session.execute(
        select(TeamAlias).where(TeamAlias.team_id == team.id, TeamAlias.alias == alias)
    ).scalar_one_or_none()
    if existing:
        existing.language = language
        existing.alias_type = alias_type
        return
    session.add(TeamAlias(team_id=team.id, alias=alias, language=language, alias_type=alias_type))


def _ensure_player_alias(session: Session, player: Player, alias: str, language: str, alias_type: str) -> None:
    if not alias:
        return
    existing = session.execute(
        select(PlayerAlias).where(PlayerAlias.player_id == player.id, PlayerAlias.alias == alias)
    ).scalar_one_or_none()
    if existing:
        existing.language = language
        existing.alias_type = alias_type
        return
    session.add(PlayerAlias(player_id=player.id, alias=alias, language=language, alias_type=alias_type))


def _dedupe_aliases(aliases: Iterable[tuple[str, str, str]]) -> list[tuple[str, str, str]]:
    seen = set()
    unique = []
    for alias, language, alias_type in aliases:
        normalized = alias.strip() if alias else ""
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        unique.append((normalized, language, alias_type))
    return unique


def _none_if_blank(value):
    if value is None:
        return None
    if isinstance(value, str):
        value = value.strip()
        return value or None
    return value


def _int_or_none(value) -> Optional[int]:
    value = _none_if_blank(value)
    if value is None:
        return None
    try:
        return int(float(value))
    except (TypeError, ValueError):
        return None


def _float_or_none(value) -> Optional[float]:
    value = _none_if_blank(value)
    if value is None:
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    return None if isnan(number) else number


def _date_or_none(value) -> Optional[date]:
    value = _none_if_blank(value)
    if value is None:
        return None
    if isinstance(value, date):
        return value
    return datetime.fromisoformat(str(value).replace("Z", "+00:00")).date()


def sync_teams(session: Session) -> int:
    from nba_api.stats.static import teams

    run = _sync_run(session, "sync-teams")
    rows = 0
    try:
        for item in teams.get_teams():
            team = session.execute(
                select(Team).where(Team.nba_team_id == item["id"])
            ).scalar_one_or_none()
            if team is None:
                team = Team(nba_team_id=item["id"], abbreviation=item["abbreviation"])
                session.add(team)
            team.abbreviation = item["abbreviation"]
            team.full_name = item["full_name"]
            team.nickname = item.get("nickname")
            team.city = item.get("city")
            team.state = item.get("state")
            team.year_founded = item.get("year_founded")
            team.chinese_name = TEAM_CHINESE_NAMES.get(team.abbreviation)
            team.is_active = True
            session.flush()

            aliases = _dedupe_aliases([
                (team.abbreviation, "en", "abbreviation"),
                (team.full_name, "en", "official"),
                (team.nickname or "", "en", "nickname"),
                (team.city or "", "en", "city"),
                (team.chinese_name or "", "zh", "official"),
                *[(alias, "zh", "common") for alias in TEAM_SHORT_ALIASES.get(team.abbreviation, [])],
            ])
            for alias, language, alias_type in aliases:
                _ensure_team_alias(session, team, alias, language, alias_type)
            rows += 1
        _finish_sync_run(session, run, "success", rows)
        return rows
    except Exception as exc:
        _finish_sync_run(session, run, "failed", rows, str(exc))
        raise


def sync_players(session: Session) -> int:
    from nba_api.stats.static import players

    run = _sync_run(session, "sync-players")
    rows = 0
    try:
        for item in players.get_players():
            player = session.execute(
                select(Player).where(Player.nba_player_id == item["id"])
            ).scalar_one_or_none()
            if player is None:
                player = Player(nba_player_id=item["id"], full_name=item["full_name"])
                session.add(player)
            player.full_name = item["full_name"]
            player.first_name = item.get("first_name")
            player.last_name = item.get("last_name")
            player.is_active = bool(item.get("is_active"))
            session.flush()

            aliases = _dedupe_aliases([
                (player.full_name, "en", "official"),
                (player.first_name or "", "en", "first_name"),
                (player.last_name or "", "en", "last_name"),
            ])
            for alias, language, alias_type in aliases:
                _ensure_player_alias(session, player, alias, language, alias_type)
            rows += 1
        _finish_sync_run(session, run, "success", rows)
        return rows
    except Exception as exc:
        _finish_sync_run(session, run, "failed", rows, str(exc))
        raise


def sync_player_profiles(
    session: Session,
    active_only: bool = True,
    limit: Optional[int] = None,
    delay_seconds: float = 0.6,
) -> tuple[int, int]:
    from nba_api.stats.endpoints import commonplayerinfo

    run = _sync_run(session, "sync-player-profiles")
    rows = 0
    failed = 0
    messages = []

    stmt = select(Player).order_by(Player.full_name)
    if active_only:
        stmt = stmt.where(Player.is_active.is_(True))
    if limit:
        stmt = stmt.limit(limit)
    players = list(session.execute(stmt).scalars())

    for index, player in enumerate(players, start=1):
        try:
            info = commonplayerinfo.CommonPlayerInfo(player_id=player.nba_player_id, timeout=20)
            df = info.get_data_frames()[0]
            if df.empty:
                failed += 1
                messages.append(f"{player.nba_player_id}: empty response")
                continue

            row = df.iloc[0].to_dict()
            player.full_name = _none_if_blank(row.get("DISPLAY_FIRST_LAST")) or player.full_name
            player.first_name = _none_if_blank(row.get("FIRST_NAME")) or player.first_name
            player.last_name = _none_if_blank(row.get("LAST_NAME")) or player.last_name
            player.birth_date = _date_or_none(row.get("BIRTHDATE"))
            player.school = _none_if_blank(row.get("SCHOOL"))
            player.country = _none_if_blank(row.get("COUNTRY"))
            player.last_affiliation = _none_if_blank(row.get("LAST_AFFILIATION"))
            player.height = _none_if_blank(row.get("HEIGHT"))
            player.weight = str(row.get("WEIGHT")).strip() if _none_if_blank(row.get("WEIGHT")) is not None else None
            player.season_exp = _int_or_none(row.get("SEASON_EXP"))
            player.jersey = str(row.get("JERSEY")).strip() if _none_if_blank(row.get("JERSEY")) is not None else None
            player.position = _none_if_blank(row.get("POSITION"))
            player.roster_status = _none_if_blank(row.get("ROSTERSTATUS"))
            player.is_active = player.roster_status == "Active"
            player.from_year = _int_or_none(row.get("FROM_YEAR"))
            player.to_year = _int_or_none(row.get("TO_YEAR"))
            player.draft_year = str(row.get("DRAFT_YEAR")).strip() if _none_if_blank(row.get("DRAFT_YEAR")) is not None else None
            player.draft_round = str(row.get("DRAFT_ROUND")).strip() if _none_if_blank(row.get("DRAFT_ROUND")) is not None else None
            player.draft_number = str(row.get("DRAFT_NUMBER")).strip() if _none_if_blank(row.get("DRAFT_NUMBER")) is not None else None
            player.player_slug = _none_if_blank(row.get("PLAYER_SLUG"))
            player.player_code = _none_if_blank(row.get("PLAYERCODE"))

            nba_team_id = _int_or_none(row.get("TEAM_ID"))
            if nba_team_id:
                team = session.execute(select(Team).where(Team.nba_team_id == nba_team_id)).scalar_one_or_none()
                player.current_team_id = team.id if team else None
            else:
                player.current_team_id = None

            aliases = _dedupe_aliases([
                (player.full_name, "en", "official"),
                (_none_if_blank(row.get("DISPLAY_LAST_COMMA_FIRST")) or "", "en", "last_comma_first"),
                (_none_if_blank(row.get("DISPLAY_FI_LAST")) or "", "en", "initial_last"),
                (player.player_slug or "", "en", "slug"),
                (player.player_code or "", "en", "code"),
            ])
            for alias, language, alias_type in aliases:
                _ensure_player_alias(session, player, alias, language, alias_type)

            rows += 1
            if index % 25 == 0:
                session.flush()
            if delay_seconds:
                sleep(delay_seconds)
        except Exception as exc:
            failed += 1
            messages.append(f"{player.nba_player_id} {player.full_name}: {exc}")
            continue

    status = "success" if failed == 0 else "partial_success"
    message = f"failed={failed}"
    if messages:
        message = f"{message}; " + " | ".join(messages[:10])
    _finish_sync_run(session, run, status, rows, message)
    return rows, failed


def _season_year_from_start_year(year: int) -> str:
    return f"{year}-{str(year + 1)[-2:]}"


def current_nba_season(today: Optional[date] = None) -> str:
    today = today or datetime.utcnow().date()
    start_year = today.year if today.month >= 10 else today.year - 1
    return _season_year_from_start_year(start_year)


def sync_draft_combine_anthro(
    session: Session,
    start_year: int = 2000,
    end_year: Optional[int] = None,
    active_only: bool = True,
    delay_seconds: float = 0.4,
) -> tuple[int, int]:
    from nba_api.stats.endpoints import draftcombineplayeranthro

    if end_year is None:
        end_year = datetime.utcnow().year

    run = _sync_run(session, "sync-draft-combine-anthro")
    rows = 0
    failed = 0
    messages = []

    player_stmt = select(Player)
    if active_only:
        player_stmt = player_stmt.where(Player.is_active.is_(True))
    players = list(session.execute(player_stmt).scalars())
    player_by_nba_id = {player.nba_player_id: player for player in players}

    for year in range(start_year, end_year + 1):
        season_year = _season_year_from_start_year(year)
        try:
            endpoint = draftcombineplayeranthro.DraftCombinePlayerAnthro(
                season_year=season_year,
                timeout=60,
            )
            df = endpoint.get_data_frames()[0]
            if df.empty:
                if delay_seconds:
                    sleep(delay_seconds)
                continue

            for raw in df.to_dict("records"):
                nba_player_id = _int_or_none(raw.get("PLAYER_ID"))
                if nba_player_id is None or nba_player_id not in player_by_nba_id:
                    continue
                player = player_by_nba_id[nba_player_id]
                record = session.execute(
                    select(DraftCombineAnthro).where(
                        DraftCombineAnthro.season_year == season_year,
                        DraftCombineAnthro.nba_player_id == nba_player_id,
                    )
                ).scalar_one_or_none()
                if record is None:
                    record = DraftCombineAnthro(season_year=season_year, nba_player_id=nba_player_id)
                    session.add(record)
                record.player_id = player.id
                record.temp_player_id = str(raw.get("TEMP_PLAYER_ID")).strip() if _none_if_blank(raw.get("TEMP_PLAYER_ID")) is not None else None
                record.first_name = _none_if_blank(raw.get("FIRST_NAME"))
                record.last_name = _none_if_blank(raw.get("LAST_NAME"))
                record.player_name = _none_if_blank(raw.get("PLAYER_NAME"))
                record.position = _none_if_blank(raw.get("POSITION"))
                record.height_wo_shoes = _float_or_none(raw.get("HEIGHT_WO_SHOES"))
                record.height_wo_shoes_ft_in = _none_if_blank(raw.get("HEIGHT_WO_SHOES_FT_IN"))
                record.height_w_shoes = _float_or_none(raw.get("HEIGHT_W_SHOES"))
                record.height_w_shoes_ft_in = _none_if_blank(raw.get("HEIGHT_W_SHOES_FT_IN"))
                record.weight = _float_or_none(raw.get("WEIGHT"))
                record.wingspan = _float_or_none(raw.get("WINGSPAN"))
                record.wingspan_ft_in = _none_if_blank(raw.get("WINGSPAN_FT_IN"))
                record.standing_reach = _float_or_none(raw.get("STANDING_REACH"))
                record.standing_reach_ft_in = _none_if_blank(raw.get("STANDING_REACH_FT_IN"))
                record.body_fat_pct = _float_or_none(raw.get("BODY_FAT_PCT"))
                record.hand_length = _float_or_none(raw.get("HAND_LENGTH"))
                record.hand_width = _float_or_none(raw.get("HAND_WIDTH"))
                rows += 1
            session.flush()
            if delay_seconds:
                sleep(delay_seconds)
        except Exception as exc:
            failed += 1
            messages.append(f"{season_year}: {exc}")
            continue

    status = "success" if failed == 0 else "partial_success"
    message = f"failed_seasons={failed}"
    if messages:
        message = f"{message}; " + " | ".join(messages[:8])
    _finish_sync_run(session, run, status, rows, message)
    return rows, failed


def _row_value(row: dict, key: str):
    return row.get(key)


def _assign_common_stats(record, row: dict, advanced: Optional[dict] = None) -> None:
    advanced = advanced or {}
    record.nba_team_id = _int_or_none(_row_value(row, "TEAM_ID"))
    record.team_abbreviation = _none_if_blank(_row_value(row, "TEAM_ABBREVIATION"))
    record.age = _float_or_none(_row_value(row, "AGE")) or _float_or_none(_row_value(row, "PLAYER_AGE"))
    record.gp = _int_or_none(_row_value(row, "GP"))
    if hasattr(record, "gs"):
        record.gs = _int_or_none(_row_value(row, "GS"))
    record.min = _float_or_none(_row_value(row, "MIN"))
    record.pts = _float_or_none(_row_value(row, "PTS"))
    record.reb = _float_or_none(_row_value(row, "REB"))
    record.ast = _float_or_none(_row_value(row, "AST"))
    record.stl = _float_or_none(_row_value(row, "STL"))
    record.blk = _float_or_none(_row_value(row, "BLK"))
    record.tov = _float_or_none(_row_value(row, "TOV"))
    record.fg_pct = _float_or_none(_row_value(row, "FG_PCT"))
    record.fg3_pct = _float_or_none(_row_value(row, "FG3_PCT"))
    record.ft_pct = _float_or_none(_row_value(row, "FT_PCT"))
    record.ts_pct = _float_or_none(_row_value(advanced, "TS_PCT"))
    record.usg_pct = _float_or_none(_row_value(advanced, "USG_PCT"))
    record.pie = _float_or_none(_row_value(advanced, "PIE"))
    record.per = None


def _assign_team_advanced_stats(record: TeamStatSummary, row: dict, team: Optional[Team]) -> None:
    record.team_id = team.id if team else None
    record.team_name = _none_if_blank(_row_value(row, "TEAM_NAME")) or (team.full_name if team else None)
    record.team_abbreviation = team.abbreviation if team else record.team_abbreviation
    record.gp = _int_or_none(_row_value(row, "GP"))
    record.w = _int_or_none(_row_value(row, "W"))
    record.l = _int_or_none(_row_value(row, "L"))
    record.w_pct = _float_or_none(_row_value(row, "W_PCT"))
    record.min = _float_or_none(_row_value(row, "MIN"))
    record.pts = _float_or_none(_row_value(row, "PTS"))
    record.reb = _float_or_none(_row_value(row, "REB"))
    record.ast = _float_or_none(_row_value(row, "AST"))
    record.blk = _float_or_none(_row_value(row, "BLK"))
    record.fg_pct = _float_or_none(_row_value(row, "FG_PCT"))
    record.fg3_pct = _float_or_none(_row_value(row, "FG3_PCT"))
    record.ft_pct = _float_or_none(_row_value(row, "FT_PCT"))
    record.off_rating = _float_or_none(_row_value(row, "OFF_RATING"))
    record.def_rating = _float_or_none(_row_value(row, "DEF_RATING"))
    record.net_rating = _float_or_none(_row_value(row, "NET_RATING"))
    record.ast_pct = _float_or_none(_row_value(row, "AST_PCT"))
    record.ast_ratio = _float_or_none(_row_value(row, "AST_RATIO"))
    record.oreb_pct = _float_or_none(_row_value(row, "OREB_PCT"))
    record.dreb_pct = _float_or_none(_row_value(row, "DREB_PCT"))
    record.reb_pct = _float_or_none(_row_value(row, "REB_PCT"))
    record.tm_tov_pct = _float_or_none(_row_value(row, "TM_TOV_PCT"))
    record.efg_pct = _float_or_none(_row_value(row, "EFG_PCT"))
    record.ts_pct = _float_or_none(_row_value(row, "TS_PCT"))
    record.pace = _float_or_none(_row_value(row, "PACE"))
    record.pie = _float_or_none(_row_value(row, "PIE"))


def sync_team_advanced_stats(
    session: Session,
    season: Optional[str] = None,
    season_type: str = "Regular Season",
) -> int:
    from nba_api.stats.endpoints import leaguedashteamstats

    season = season or current_nba_season()
    run = _sync_run(session, "sync-team-advanced-stats")
    rows = 0
    try:
        base = leaguedashteamstats.LeagueDashTeamStats(
            season=season,
            season_type_all_star=season_type,
            measure_type_detailed_defense="Base",
            per_mode_detailed="PerGame",
            timeout=90,
        ).get_data_frames()[0]
        advanced = leaguedashteamstats.LeagueDashTeamStats(
            season=season,
            season_type_all_star=season_type,
            measure_type_detailed_defense="Advanced",
            per_mode_detailed="PerGame",
            timeout=90,
        ).get_data_frames()[0]
        base_by_team = {
            _int_or_none(row.get("TEAM_ID")): row
            for row in base.to_dict("records")
        }
        teams = {
            team.nba_team_id: team
            for team in session.execute(select(Team)).scalars()
        }
        for advanced_row in advanced.to_dict("records"):
            row = dict(base_by_team.get(_int_or_none(advanced_row.get("TEAM_ID")), {}))
            for key, value in advanced_row.items():
                if _none_if_blank(value) is not None:
                    row[key] = value
            nba_team_id = _int_or_none(row.get("TEAM_ID"))
            if nba_team_id is None:
                continue
            record = session.execute(
                select(TeamStatSummary).where(
                    TeamStatSummary.season_id == season,
                    TeamStatSummary.season_type == season_type,
                    TeamStatSummary.nba_team_id == nba_team_id,
                )
            ).scalar_one_or_none()
            if record is None:
                record = TeamStatSummary(
                    season_id=season,
                    season_type=season_type,
                    nba_team_id=nba_team_id,
                )
                session.add(record)
            _assign_team_advanced_stats(record, row, teams.get(nba_team_id))
            rows += 1
        session.flush()
        _finish_sync_run(
            session,
            run,
            "success",
            rows,
            f"season={season}; season_type={season_type}; advanced team ratings stored",
        )
    except Exception as exc:
        _finish_sync_run(session, run, "failed", rows, str(exc))
        raise
    return rows


def sync_player_season_stats(
    session: Session,
    season: Optional[str] = None,
    season_type: str = "Regular Season",
) -> int:
    from nba_api.stats.endpoints import leaguedashplayerstats

    season = season or current_nba_season()
    run = _sync_run(session, "sync-player-season-stats")
    rows = 0
    try:
        base = leaguedashplayerstats.LeagueDashPlayerStats(
            season=season,
            season_type_all_star=season_type,
            measure_type_detailed_defense="Base",
            per_mode_detailed="PerGame",
            timeout=60,
        ).get_data_frames()[0]
        advanced = leaguedashplayerstats.LeagueDashPlayerStats(
            season=season,
            season_type_all_star=season_type,
            measure_type_detailed_defense="Advanced",
            per_mode_detailed="PerGame",
            timeout=60,
        ).get_data_frames()[0]
        advanced_by_player = {
            (_int_or_none(row.get("PLAYER_ID")), _int_or_none(row.get("TEAM_ID"))): row
            for row in advanced.to_dict("records")
        }
        players = {
            player.nba_player_id: player
            for player in session.execute(select(Player)).scalars()
        }
        for row in base.to_dict("records"):
            nba_player_id = _int_or_none(row.get("PLAYER_ID"))
            if nba_player_id is None:
                continue
            nba_team_id = _int_or_none(row.get("TEAM_ID"))
            player = players.get(nba_player_id)
            summary = session.execute(
                select(PlayerStatSummary).where(
                    PlayerStatSummary.scope == "season",
                    PlayerStatSummary.season_id == season,
                    PlayerStatSummary.season_type == season_type,
                    PlayerStatSummary.nba_player_id == nba_player_id,
                )
            ).scalar_one_or_none()
            if summary is None:
                summary = PlayerStatSummary(
                    scope="season",
                    season_id=season,
                    season_type=season_type,
                    nba_player_id=nba_player_id,
                )
                session.add(summary)
            summary.player_id = player.id if player else None
            summary.player_name = _none_if_blank(row.get("PLAYER_NAME"))
            _assign_common_stats(summary, row, advanced_by_player.get((nba_player_id, nba_team_id)))

            team_abbr = _none_if_blank(row.get("TEAM_ABBREVIATION")) or ""
            season_record = session.execute(
                select(PlayerSeasonStat).where(
                    PlayerSeasonStat.season_id == season,
                    PlayerSeasonStat.season_type == season_type,
                    PlayerSeasonStat.nba_player_id == nba_player_id,
                    PlayerSeasonStat.team_abbreviation == team_abbr,
                )
            ).scalar_one_or_none()
            if season_record is None:
                season_record = PlayerSeasonStat(
                    season_id=season,
                    season_type=season_type,
                    nba_player_id=nba_player_id,
                    team_abbreviation=team_abbr,
                )
                session.add(season_record)
            season_record.player_id = player.id if player else None
            _assign_common_stats(season_record, row, advanced_by_player.get((nba_player_id, nba_team_id)))
            rows += 1
        session.flush()
        _finish_sync_run(session, run, "success", rows, f"season={season}; PER unavailable in NBA official endpoint; PIE stored")
    except Exception as exc:
        _finish_sync_run(session, run, "failed", rows, str(exc))
        raise
    return rows


def sync_player_career_stats(
    session: Session,
    active_only: bool = True,
    limit: Optional[int] = None,
    delay_seconds: float = 0.4,
) -> tuple[int, int]:
    from nba_api.stats.endpoints import playercareerstats

    run = _sync_run(session, "sync-player-career-stats")
    rows = 0
    failed = 0
    messages = []

    stmt = select(Player).order_by(Player.full_name)
    if active_only:
        stmt = stmt.where(Player.is_active.is_(True))
    if limit:
        stmt = stmt.limit(limit)
    players = list(session.execute(stmt).scalars())

    for index, player in enumerate(players, start=1):
        try:
            endpoint = playercareerstats.PlayerCareerStats(
                player_id=player.nba_player_id,
                per_mode36="PerGame",
                timeout=60,
            )
            data_frames = endpoint.get_data_frames()
            season_df = data_frames[0]
            career_df = data_frames[1]

            for row in season_df.to_dict("records"):
                season_id = _none_if_blank(row.get("SEASON_ID"))
                if not season_id:
                    continue
                team_abbr = _none_if_blank(row.get("TEAM_ABBREVIATION")) or ""
                season_record = session.execute(
                    select(PlayerSeasonStat).where(
                        PlayerSeasonStat.season_id == season_id,
                        PlayerSeasonStat.season_type == "Regular Season",
                        PlayerSeasonStat.nba_player_id == player.nba_player_id,
                        PlayerSeasonStat.team_abbreviation == team_abbr,
                    )
                ).scalar_one_or_none()
                if season_record is None:
                    season_record = PlayerSeasonStat(
                        season_id=season_id,
                        season_type="Regular Season",
                        nba_player_id=player.nba_player_id,
                        team_abbreviation=team_abbr,
                    )
                    session.add(season_record)
                season_record.player_id = player.id
                _assign_common_stats(season_record, row)

            if not career_df.empty:
                row = career_df.iloc[0].to_dict()
                career = session.execute(
                    select(PlayerStatSummary).where(
                        PlayerStatSummary.scope == "career",
                        PlayerStatSummary.season_id == "career",
                        PlayerStatSummary.season_type == "Regular Season",
                        PlayerStatSummary.nba_player_id == player.nba_player_id,
                    )
                ).scalar_one_or_none()
                if career is None:
                    career = PlayerStatSummary(
                        scope="career",
                        season_id="career",
                        season_type="Regular Season",
                        nba_player_id=player.nba_player_id,
                    )
                    session.add(career)
                career.player_id = player.id
                career.player_name = player.full_name
                _assign_common_stats(career, row)
                rows += 1

            if index % 20 == 0:
                session.flush()
            if delay_seconds:
                sleep(delay_seconds)
        except Exception as exc:
            failed += 1
            messages.append(f"{player.nba_player_id} {player.full_name}: {exc}")
            continue

    status = "success" if failed == 0 else "partial_success"
    message = f"failed={failed}; PER/TS%/USG% unavailable in PlayerCareerStats career endpoint"
    if messages:
        message = f"{message}; " + " | ".join(messages[:8])
    _finish_sync_run(session, run, status, rows, message)
    return rows, failed


def import_aliases(session: Session, rows: Iterable[dict]) -> int:
    imported = 0
    for row in rows:
        entity_type = row["entity_type"].strip().lower()
        official_id = int(row["official_id"])
        alias = row["alias"].strip()
        language = row.get("language", "zh").strip() or "zh"
        alias_type = row.get("alias_type", "common").strip() or "common"
        if entity_type == "player":
            player = session.execute(
                select(Player).where(Player.nba_player_id == official_id)
            ).scalar_one()
            _ensure_player_alias(session, player, alias, language, alias_type)
            if language == "zh" and alias_type in {"official", "common"} and not player.chinese_name:
                player.chinese_name = alias
        elif entity_type == "team":
            team = session.execute(
                select(Team).where(Team.nba_team_id == official_id)
            ).scalar_one()
            _ensure_team_alias(session, team, alias, language, alias_type)
            if language == "zh" and alias_type in {"official", "common"} and not team.chinese_name:
                team.chinese_name = alias
        else:
            raise ValueError(f"Unsupported entity_type: {entity_type}")
        imported += 1
    return imported
