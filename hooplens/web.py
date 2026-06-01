import re
from datetime import datetime
from pathlib import Path
from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy import delete, func, or_, select
from sqlalchemy.orm import Session, selectinload

from hooplens.admin_page import ADMIN_HTML
from hooplens.config import get_settings
from hooplens.db import SessionLocal, init_db
from hooplens.llm_sql import execute_model_sql, generate_sql_with_model, route_schema_intent
from hooplens.models import Player, PlayerAlias, PlayerSeasonStat, PlayerStatSummary, SyncRun, Team, TeamAlias, TeamStatSummary
from hooplens.models import DraftCombineAnthro
from hooplens.schemas import (
    AdminPlayerOut,
    DataSummaryOut,
    DraftCombineAnthroOut,
    PlayerOut,
    PlayerStatBundleOut,
    PlayerUpdate,
    SyncRunOut,
    TeamCreate,
    TeamOut,
    TeamStatOut,
    TeamUpdate,
)
from hooplens.sync import (
    current_nba_season,
    sync_draft_combine_anthro,
    sync_player_career_stats,
    sync_player_profiles,
    sync_player_season_stats,
    sync_players,
    sync_team_advanced_stats,
    sync_teams,
)

app = FastAPI(title="HoopLens API")


class DataQueryRequest(BaseModel):
    question: str
    use_model: bool = True


class ModelConfigUpdate(BaseModel):
    enabled: Optional[bool] = None
    provider: Optional[str] = None
    base_url: Optional[str] = None
    model_name: Optional[str] = None
    api_key: Optional[str] = None


SYNC_TASKS = [
    {
        "id": "teams-core",
        "name": "球队主数据",
        "category": "球队",
        "description": "同步 NBA 官方球队基础信息、简称、城市和中文展示基础。",
        "source": "nba_api.stats.static.teams",
        "frequency": "低频，球队变动时刷新",
        "enabled": True,
        "job_names": ["sync-teams"],
    },
    {
        "id": "players-core",
        "name": "球员主数据",
        "category": "球员",
        "description": "同步 NBA 官方球员基础名单，用于发现新入库球员。",
        "source": "nba_api.stats.static.players",
        "frequency": "每日或名单变动后刷新",
        "enabled": True,
        "job_names": ["sync-players"],
    },
    {
        "id": "active-player-profiles",
        "name": "现役球员档案补齐",
        "category": "球员",
        "description": "用 commonplayerinfo 补齐现役球员身高、体重、生日、学校、国家、选秀、当前球队等字段。",
        "source": "nba_api.stats.endpoints.commonplayerinfo",
        "frequency": "每日手动刷新",
        "enabled": True,
        "job_names": ["sync-player-profiles"],
    },
    {
        "id": "active-draft-anthro",
        "name": "现役球员静态天赋",
        "category": "球员",
        "description": "同步 Draft Combine Anthro 体测数据，包括臂展、站立摸高、手长、手宽等。",
        "source": "nba_api.stats.endpoints.draftcombineplayeranthro",
        "frequency": "新秀入库后刷新",
        "enabled": True,
        "job_names": ["sync-draft-combine-anthro"],
    },
    {
        "id": "rookie-foundation",
        "name": "新入选球员数据包",
        "category": "球员",
        "description": "先刷新球员名单，再补齐现役档案和近年联合试训体测数据。",
        "source": "players + commonplayerinfo + draft combine anthro",
        "frequency": "选秀后或赛季名单更新后刷新",
        "enabled": True,
        "job_names": ["sync-players", "sync-player-profiles", "sync-draft-combine-anthro"],
    },
    {
        "id": "player-season-stats",
        "name": "球员赛季场均",
        "category": "球员统计",
        "description": "同步当前 NBA 赛季球员场均得分、篮板、助攻、盖帽、真实命中率、使用率和 PIE。",
        "source": "nba_api.stats.endpoints.leaguedashplayerstats",
        "frequency": "比赛日后手动刷新",
        "enabled": True,
        "job_names": ["sync-player-season-stats"],
    },
    {
        "id": "player-career-stats",
        "name": "球员生涯数据",
        "category": "球员统计",
        "description": "同步现役球员常规赛生涯场均和逐赛季明细，用于球员详情页生涯数据。",
        "source": "nba_api.stats.endpoints.playercareerstats",
        "frequency": "低频刷新",
        "enabled": True,
        "job_names": ["sync-player-career-stats"],
    },
    {
        "id": "team-advanced-stats",
        "name": "球队高阶数据",
        "category": "球队统计",
        "description": "同步球队进攻效率、防守效率、助攻率、篮板率、真实命中率、节奏和 PIE 等 Advanced 指标。",
        "source": "nba_api.stats.endpoints.leaguedashteamstats",
        "frequency": "比赛日后手动刷新",
        "enabled": True,
        "job_names": ["sync-team-advanced-stats"],
    },
    {
        "id": "scoreboard-games",
        "name": "比分与比赛列表",
        "category": "比赛",
        "description": "按日期同步比赛列表、状态、主客队、比分、每节得分。下一步建 games 表后接入。",
        "source": "nba_api.stats.endpoints.scoreboardv2",
        "frequency": "比赛日每日刷新",
        "enabled": False,
        "job_names": ["sync-scoreboard-games"],
    },
    {
        "id": "player-game-stats",
        "name": "球员比赛数据",
        "category": "比赛",
        "description": "按 GAME_ID 同步球员 Box Score。下一步建 player_game_stats 表后接入。",
        "source": "nba_api.stats.endpoints.boxscoretraditionalv2",
        "frequency": "比赛结束后刷新",
        "enabled": False,
        "job_names": ["sync-player-game-stats"],
    },
    {
        "id": "team-game-stats",
        "name": "球队比赛数据",
        "category": "比赛",
        "description": "按 GAME_ID 同步球队 Box Score、四因素和高级数据。下一步建 team_game_stats 表后接入。",
        "source": "nba_api.stats.endpoints.boxscoretraditionalv2 / boxscoreadvancedv2",
        "frequency": "比赛结束后刷新",
        "enabled": False,
        "job_names": ["sync-team-game-stats"],
    },
]


def _draft_combine_end_year() -> int:
    now = datetime.utcnow()
    return now.year - 1 if now.month < 7 else now.year


def _sync_run_payload(run: Optional[SyncRun]) -> Optional[dict]:
    if run is None:
        return None
    return {
        "job_name": run.job_name,
        "status": run.status,
        "started_at": run.started_at,
        "finished_at": run.finished_at,
        "rows_upserted": run.rows_upserted,
        "message": run.message,
    }


def _task_with_latest_run(task: dict, latest_by_job: dict[str, SyncRun]) -> dict:
    latest_runs = [latest_by_job[name] for name in task["job_names"] if name in latest_by_job]
    latest_run = max(latest_runs, key=lambda run: run.started_at) if latest_runs else None
    data = dict(task)
    data["latest_run"] = _sync_run_payload(latest_run)
    return data


def _selected_stats_stmt(scope: str, season: str, season_type: str = "Regular Season"):
    if scope == "career":
        return select(PlayerStatSummary).where(
            PlayerStatSummary.scope == "career",
            PlayerStatSummary.season_id == "career",
            PlayerStatSummary.season_type == "Regular Season",
        )
    return select(PlayerStatSummary).where(
        PlayerStatSummary.scope == "season",
        PlayerStatSummary.season_id == season,
        PlayerStatSummary.season_type == season_type,
    )


def _selected_team_stats_stmt(season: str, season_type: str = "Regular Season"):
    return select(TeamStatSummary).where(
        TeamStatSummary.season_id == season,
        TeamStatSummary.season_type == season_type,
    )


PLAYER_METRICS = {
    "得分": ("pts", "得分", 1),
    "场均得分": ("pts", "得分", 1),
    "篮板": ("reb", "篮板", 1),
    "场均篮板": ("reb", "篮板", 1),
    "助攻": ("ast", "助攻", 1),
    "场均助攻": ("ast", "助攻", 1),
    "抢断": ("stl", "抢断", 1),
    "盖帽": ("blk", "盖帽", 1),
    "真实命中率": ("ts_pct", "真实命中率", 3),
    "ts": ("ts_pct", "真实命中率", 3),
    "ts%": ("ts_pct", "真实命中率", 3),
    "投篮命中率": ("fg_pct", "投篮命中率", 3),
    "三分命中率": ("fg3_pct", "三分命中率", 3),
    "使用率": ("usg_pct", "使用率", 3),
    "pie": ("pie", "PIE", 3),
}

TEAM_METRICS = {
    "进攻效率": ("off_rating", "进攻效率", 1),
    "防守效率": ("def_rating", "防守效率", 1),
    "净效率": ("net_rating", "净效率", 1),
    "助攻率": ("ast_pct", "助攻率", 3),
    "篮板率": ("reb_pct", "篮板率", 3),
    "进攻篮板率": ("oreb_pct", "进攻篮板率", 3),
    "防守篮板率": ("dreb_pct", "防守篮板率", 3),
    "真实命中率": ("ts_pct", "真实命中率", 3),
    "有效命中率": ("efg_pct", "有效命中率", 3),
    "失误率": ("tm_tov_pct", "失误率", 3),
    "节奏": ("pace", "节奏", 1),
    "胜率": ("w_pct", "胜率", 3),
    "pie": ("pie", "PIE", 3),
}


def _normalize_question(text: str) -> str:
    return re.sub(r"\s+", "", text.lower())


def _season_from_question(question: str) -> str:
    match = re.search(r"(20\d{2})\s*[-—~到]\s*(\d{2})", question)
    if match:
        return f"{match.group(1)}-{match.group(2)}"
    if "上赛季" in question:
        current = current_nba_season()
        start = int(current[:4]) - 1
        return f"{start}-{str(start + 1)[-2:]}"
    return current_nba_season()


def _season_type_from_question(question: str) -> str:
    return "Playoffs" if "季后赛" in question else "Regular Season"


CHINESE_NUMBERS = {
    "一": 1,
    "二": 2,
    "两": 2,
    "三": 3,
    "四": 4,
    "五": 5,
    "六": 6,
    "七": 7,
    "八": 8,
    "九": 9,
    "十": 10,
}


def _int_from_chinese_number(text: str) -> Optional[int]:
    if text in CHINESE_NUMBERS:
        return CHINESE_NUMBERS[text]
    if text.startswith("十") and len(text) == 2:
        return 10 + CHINESE_NUMBERS.get(text[1], 0)
    if text.endswith("十") and len(text) == 2:
        return CHINESE_NUMBERS.get(text[0], 0) * 10
    if "十" in text and len(text) == 3:
        left, right = text.split("十", 1)
        return CHINESE_NUMBERS.get(left, 0) * 10 + CHINESE_NUMBERS.get(right, 0)
    return None


def _limit_from_question(question: str, default: int = 10) -> int:
    match = re.search(r"(?:top|前|前\s*)(\d+)", question.lower())
    if match:
        return max(1, min(50, int(match.group(1))))
    match = re.search(r"前([一二两三四五六七八九十]{1,3})", question)
    if match:
        number = _int_from_chinese_number(match.group(1))
        if number:
            return max(1, min(50, number))
    match = re.search(r"(\d+)\s*(?:名|个|位)", question)
    if match and ("排行" in question or "最高" in question or "前" in question):
        return max(1, min(50, int(match.group(1))))
    return default


def _is_team_stat_question(normalized: str) -> bool:
    return any(keyword in normalized for keyword in ["进攻效率", "防守效率", "净效率", "助攻率", "篮板率", "胜率", "节奏"])


def _is_player_ranking_question(normalized: str) -> bool:
    return any(_normalize_question(keyword) in normalized for keyword in PLAYER_METRICS)


def _metric_from_question(question: str, metrics: dict[str, tuple[str, str, int]], default_key: str):
    normalized = _normalize_question(question)
    for keyword, metric in sorted(metrics.items(), key=lambda item: len(item[0]), reverse=True):
        if _normalize_question(keyword) in normalized:
            return metric
    return metrics[default_key]


def _fmt_query_value(value: Optional[float], metric_key: str, digits: int = 1):
    if value is None:
        return None
    if metric_key.endswith("_pct") or metric_key in {"fg_pct", "fg3_pct", "ft_pct", "ts_pct", "usg_pct", "w_pct", "pie"}:
        return round(float(value) * 100, 1)
    return round(float(value), digits)


def _find_player_for_question(session: Session, question: str) -> Optional[Player]:
    pattern = f"%{question.strip()}%"
    exact_alias = session.execute(
        select(Player)
        .join(PlayerAlias, PlayerAlias.player_id == Player.id, isouter=True)
        .where(or_(Player.full_name.ilike(pattern), Player.chinese_name.ilike(pattern), PlayerAlias.alias.ilike(pattern)))
        .limit(1)
    ).scalar_one_or_none()
    if exact_alias:
        return exact_alias
    normalized = _normalize_question(question)
    players = session.execute(
        select(Player).options(selectinload(Player.aliases)).where(Player.is_active.is_(True)).limit(800)
    ).scalars()
    for player in players:
        names = [player.full_name, player.chinese_name or "", *[alias.alias for alias in player.aliases]]
        if any(name and _normalize_question(name) in normalized for name in names):
            return player
    return None


def _find_team_for_question(session: Session, question: str) -> Optional[Team]:
    normalized = _normalize_question(question)
    teams = session.execute(select(Team).options(selectinload(Team.aliases))).scalars()
    for team in teams:
        names = [team.full_name, team.chinese_name or "", team.abbreviation, team.nickname or "", *[alias.alias for alias in team.aliases]]
        if any(name and _normalize_question(name) in normalized for name in names):
            return team
    return None


def _query_player_ranking(session: Session, question: str, team: Optional[Team] = None) -> dict:
    season = _season_from_question(question)
    season_type = _season_type_from_question(question)
    limit = _limit_from_question(question)
    metric_key, metric_label, digits = _metric_from_question(question, PLAYER_METRICS, "得分")
    metric_column = getattr(PlayerStatSummary, metric_key)
    stmt = (
        select(PlayerStatSummary, Player, Team)
        .join(Player, Player.nba_player_id == PlayerStatSummary.nba_player_id)
        .join(Team, Team.nba_team_id == PlayerStatSummary.nba_team_id, isouter=True)
        .where(PlayerStatSummary.scope == "season")
        .where(PlayerStatSummary.season_id == season)
        .where(PlayerStatSummary.season_type == season_type)
        .where(metric_column.is_not(None))
    )
    if team:
        stmt = stmt.where(PlayerStatSummary.nba_team_id == team.nba_team_id)
    stmt = stmt.order_by(metric_column.desc()).limit(limit)
    rows = []
    for rank, (stat, player, row_team) in enumerate(session.execute(stmt).all(), start=1):
        value = _fmt_query_value(getattr(stat, metric_key), metric_key, digits)
        rows.append({
            "排名": rank,
            "球员": player.chinese_name or player.full_name,
            "英文名": player.full_name,
            "球队": row_team.abbreviation if row_team else stat.team_abbreviation,
            metric_label: value,
        })
    team_scope = f"{team.chinese_name or team.full_name}" if team else "球员"
    team_sql = f"AND ps.nba_team_id = {team.nba_team_id} " if team else ""
    return {
        "source": "rule",
        "confidence": 0.9 if team else 0.88,
        "intent": "team_player_ranking" if team else "player_ranking",
        "answer": f"{season} {('季后赛' if season_type == 'Playoffs' else '常规赛')}{team_scope}{metric_label}前 {limit} 如下。",
        "columns": list(rows[0].keys()) if rows else ["排名", "球员", "球队", metric_label],
        "rows": rows,
        "chart": {"type": "bar", "x": "球员", "y": metric_label, "title": f"{team_scope}{metric_label}排行"},
        "sql": (
            "SELECT p.full_name, t.abbreviation, ps.{metric} FROM player_stat_summaries ps "
            "JOIN players p ON p.nba_player_id = ps.nba_player_id "
            "LEFT JOIN teams t ON t.nba_team_id = ps.nba_team_id "
            "WHERE ps.scope = 'season' AND ps.season_id = '{season}' AND ps.season_type = '{season_type}' "
            "{team_sql}"
            "ORDER BY ps.{metric} DESC LIMIT {limit};"
        ).format(metric=metric_key, season=season, season_type=season_type, team_sql=team_sql, limit=limit),
    }


def _query_player_profile_stat(session: Session, question: str, player: Player) -> dict:
    season = _season_from_question(question)
    season_type = _season_type_from_question(question)
    scope = "career" if "生涯" in question else "season"
    metric_key, metric_label, digits = _metric_from_question(question, PLAYER_METRICS, "得分")
    stmt = _selected_stats_stmt(scope, season, season_type).where(PlayerStatSummary.nba_player_id == player.nba_player_id)
    stat = session.execute(stmt).scalar_one_or_none()
    row = {
        "球员": player.chinese_name or player.full_name,
        "英文名": player.full_name,
        "范围": "生涯" if scope == "career" else f"{season} {'季后赛' if season_type == 'Playoffs' else '常规赛'}",
        metric_label: _fmt_query_value(getattr(stat, metric_key), metric_key, digits) if stat else None,
        "得分": _fmt_query_value(stat.pts, "pts") if stat else None,
        "篮板": _fmt_query_value(stat.reb, "reb") if stat else None,
        "助攻": _fmt_query_value(stat.ast, "ast") if stat else None,
        "TS%": _fmt_query_value(stat.ts_pct, "ts_pct") if stat else None,
    }
    return {
        "source": "rule",
        "confidence": 0.82,
        "intent": "player_stat_lookup",
        "answer": f"{row['球员']}的{row['范围']}{metric_label}是 {row[metric_label] if row[metric_label] is not None else '暂无数据'}。",
        "columns": list(row.keys()),
        "rows": [row],
        "chart": {"type": "placeholder", "title": "单球员指标图表占位"},
        "sql": f"SELECT * FROM player_stat_summaries WHERE nba_player_id = {player.nba_player_id} AND scope = '{scope}' LIMIT 1;",
    }


def _query_team_stat(session: Session, question: str, team: Optional[Team] = None) -> dict:
    season = _season_from_question(question)
    season_type = _season_type_from_question(question)
    limit = _limit_from_question(question)
    metric_key, metric_label, digits = _metric_from_question(question, TEAM_METRICS, "进攻效率")
    metric_column = getattr(TeamStatSummary, metric_key)
    if team:
        stmt = _selected_team_stats_stmt(season, season_type).where(TeamStatSummary.nba_team_id == team.nba_team_id)
        stat = session.execute(stmt).scalar_one_or_none()
        row = {
            "球队": team.chinese_name or team.full_name,
            "英文名": team.full_name,
            "范围": f"{season} {'季后赛' if season_type == 'Playoffs' else '常规赛'}",
            metric_label: _fmt_query_value(getattr(stat, metric_key), metric_key, digits) if stat else None,
            "进攻效率": _fmt_query_value(stat.off_rating, "off_rating") if stat else None,
            "防守效率": _fmt_query_value(stat.def_rating, "def_rating") if stat else None,
            "助攻率": _fmt_query_value(stat.ast_pct, "ast_pct") if stat else None,
            "篮板率": _fmt_query_value(stat.reb_pct, "reb_pct") if stat else None,
        }
        return {
            "source": "rule",
            "confidence": 0.84,
            "intent": "team_stat_lookup",
            "answer": f"{row['球队']}的{row['范围']}{metric_label}是 {row[metric_label] if row[metric_label] is not None else '暂无数据'}。",
            "columns": list(row.keys()),
            "rows": [row],
            "chart": {"type": "placeholder", "title": "球队指标图表占位"},
            "sql": f"SELECT * FROM team_stat_summaries WHERE nba_team_id = {team.nba_team_id} AND season_id = '{season}' AND season_type = '{season_type}' LIMIT 1;",
        }
    order_clause = metric_column.asc() if metric_key == "def_rating" else metric_column.desc()
    stmt = (
        _selected_team_stats_stmt(season, season_type)
        .where(metric_column.is_not(None))
        .order_by(order_clause)
        .limit(limit)
    )
    rows = []
    for rank, stat in enumerate(session.execute(stmt).scalars(), start=1):
        rows.append({
            "排名": rank,
            "球队": stat.team_name,
            metric_label: _fmt_query_value(getattr(stat, metric_key), metric_key, digits),
            "进攻效率": _fmt_query_value(stat.off_rating, "off_rating"),
            "防守效率": _fmt_query_value(stat.def_rating, "def_rating"),
            "净效率": _fmt_query_value(stat.net_rating, "net_rating"),
        })
    return {
        "source": "rule",
        "confidence": 0.86,
        "intent": "team_ranking",
        "answer": f"{season} {('季后赛' if season_type == 'Playoffs' else '常规赛')}球队{metric_label}前 {limit} 如下。",
        "columns": list(rows[0].keys()) if rows else ["排名", "球队", metric_label],
        "rows": rows,
        "chart": {"type": "bar", "x": "球队", "y": metric_label, "title": f"球队{metric_label}排行"},
        "sql": (
            "SELECT team_name, {metric} FROM team_stat_summaries "
            "WHERE season_id = '{season}' AND season_type = '{season_type}' "
            "ORDER BY {metric} {direction} LIMIT {limit};"
        ).format(metric=metric_key, season=season, season_type=season_type, direction="ASC" if metric_key == "def_rating" else "DESC", limit=limit),
    }


def _fallback_query_response(question: str) -> dict:
    return {
        "source": "template",
        "confidence": 0.22,
        "intent": "clarification_needed",
        "answer": "我还不能稳定识别这个问题。你可以换成更明确的表达，例如指定球员/球队、赛季和指标。",
        "columns": ["可尝试问题"],
        "rows": [
            {"可尝试问题": "2025-26赛季得分前10的球员是谁？"},
            {"可尝试问题": "湖人本赛季进攻效率是多少？"},
            {"可尝试问题": "本赛季球队防守效率前10是谁？"},
            {"可尝试问题": "詹姆斯生涯场均得分是多少？"},
        ],
        "chart": {"type": "placeholder", "title": "未命中规则，暂不生成图表"},
        "sql": "-- 未命中本地规则；后续可交给 Text-to-SQL 模型生成 SELECT 语句。",
    }


ENV_PATH = Path(".env")


def _mask_secret(value: Optional[str]) -> Optional[str]:
    if not value:
        return None
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:3]}...{value[-4:]}"


def _model_config_payload() -> dict:
    settings = get_settings()
    return {
        "enabled": settings.model_enabled,
        "provider": settings.model_provider,
        "base_url": settings.model_base_url,
        "model_name": settings.model_name,
        "api_key_configured": bool(settings.model_api_key),
        "api_key_masked": _mask_secret(settings.model_api_key),
    }


def _write_env_values(updates: dict[str, str]) -> None:
    existing: dict[str, str] = {}
    passthrough: list[str] = []
    if ENV_PATH.exists():
        for raw_line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                passthrough.append(raw_line)
                continue
            key, value = raw_line.split("=", 1)
            existing[key.strip()] = value.strip()
    existing.update(updates)
    ordered_keys = [
        "DATABASE_URL",
        "MODEL_ENABLED",
        "MODEL_PROVIDER",
        "MODEL_BASE_URL",
        "MODEL_NAME",
        "MODEL_API_KEY",
        "MODEL_TIMEOUT_SECONDS",
    ]
    lines = [line for line in passthrough if line.strip()]
    written = set()
    for key in ordered_keys:
        if key in existing:
            lines.append(f"{key}={existing[key]}")
            written.add(key)
    for key, value in existing.items():
        if key not in written:
            lines.append(f"{key}={value}")
    ENV_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    get_settings.cache_clear()


def _query_with_model(session: Session, question: str, local_intent: Optional[str] = None) -> dict:
    intent = route_schema_intent(question, local_intent)
    model_result = generate_sql_with_model(question, intent, get_settings(), current_nba_season())
    columns, rows = execute_model_sql(session, model_result.sql)
    answer = model_result.explanation
    if rows:
        answer = f"{answer} 共返回 {len(rows)} 条结果。"
    else:
        answer = f"{answer} 当前没有查到匹配记录。"
    chart = {"type": "placeholder", "title": "模型查询结果图表占位"}
    if rows and len(columns) >= 2:
        numeric_columns = [col for col in columns if isinstance(rows[0].get(col), (int, float))]
        label_columns = [col for col in columns if col not in numeric_columns]
        if numeric_columns and label_columns:
            chart = {"type": "bar", "x": label_columns[0], "y": numeric_columns[0], "title": "模型查询结果预览"}
    return {
        "source": "model",
        "confidence": 0.66,
        "intent": intent,
        "answer": answer,
        "columns": columns,
        "rows": rows,
        "chart": chart,
        "sql": model_result.sql,
    }


def get_session():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """
    <!doctype html>
    <html lang="zh-CN">
      <head>
        <meta charset="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <title>HoopLens 数据底座</title>
        <style>
          body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 40px; color: #161616; }
          main { max-width: 880px; }
          h1 { font-size: 28px; margin-bottom: 8px; }
          p { color: #555; line-height: 1.6; }
          a { color: #0b57d0; }
          code { background: #f3f4f6; padding: 2px 6px; border-radius: 4px; }
          ul { line-height: 1.9; }
        </style>
      </head>
      <body>
        <main>
          <h1>HoopLens 数据底座</h1>
          <p>基础球队、球员与别名库已经接入。当前阶段先验证数据主表，再继续扩展赛季统计与比赛日志。</p>
          <ul>
            <li><a href="/summary">/summary</a>：数据量与最近同步记录</li>
            <li><a href="/admin">/admin</a>：数据管理后台</li>
            <li><a href="/teams">/teams</a>：球队主数据</li>
            <li><a href="/players?active_only=true&limit=50">/players</a>：球员主数据</li>
            <li><a href="/sync-runs">/sync-runs</a>：同步任务记录</li>
            <li><a href="/docs">/docs</a>：API 文档</li>
          </ul>
        </main>
      </body>
    </html>
    """


@app.get("/admin", response_class=HTMLResponse)
def admin() -> str:
    return ADMIN_HTML


@app.get("/admin/api/model-config")
def admin_model_config() -> dict:
    return _model_config_payload()


@app.patch("/admin/api/model-config")
def admin_update_model_config(payload: ModelConfigUpdate) -> dict:
    updates: dict[str, str] = {}
    if payload.enabled is not None:
        updates["MODEL_ENABLED"] = "true" if payload.enabled else "false"
    if payload.provider is not None:
        updates["MODEL_PROVIDER"] = payload.provider.strip() or "deepseek"
    if payload.base_url is not None:
        updates["MODEL_BASE_URL"] = payload.base_url.strip() or "https://api.deepseek.com"
    if payload.model_name is not None:
        updates["MODEL_NAME"] = payload.model_name.strip() or "deepseek-v4-flash"
    if payload.api_key is not None and payload.api_key.strip():
        updates["MODEL_API_KEY"] = payload.api_key.strip()
    if updates:
        _write_env_values(updates)
    return _model_config_payload()


@app.post("/admin/api/query")
def admin_query_data(payload: DataQueryRequest, session: Session = Depends(get_session)) -> dict:
    question = payload.question.strip()
    if not question:
        raise HTTPException(status_code=400, detail="Question is required")

    normalized = _normalize_question(question)
    team = _find_team_for_question(session, question)
    player = _find_player_for_question(session, question)

    if team and _is_team_stat_question(normalized):
        result = _query_team_stat(session, question, team)
    elif team and _is_player_ranking_question(normalized):
        result = _query_player_ranking(session, question, team)
    elif player:
        result = _query_player_profile_stat(session, question, player)
    elif _is_team_stat_question(normalized):
        result = _query_team_stat(session, question)
    elif _is_player_ranking_question(normalized):
        result = _query_player_ranking(session, question)
    else:
        result = _fallback_query_response(question)

    model_error = None
    if payload.use_model and result["source"] == "template":
        settings = get_settings()
        if settings.model_enabled and settings.model_api_key:
            try:
                result = _query_with_model(session, question, result.get("intent"))
            except Exception as exc:
                model_error = str(exc)
        elif settings.model_enabled:
            model_error = "模型已开启，但尚未配置 API Key"

    result["question"] = question
    if model_error:
        result["model_error"] = model_error
    result["engine"] = {
        "rule": "local deterministic rules",
        "template": "local template fallback",
        "model": get_settings().model_name,
    }.get(result["source"], result["source"])
    result["suggestions"] = [
        "2025-26赛季得分前10的球员是谁？",
        "湖人本赛季进攻效率是多少？",
        "本赛季球队防守效率前10是谁？",
        "詹姆斯生涯场均得分是多少？",
    ]
    return result


@app.get("/summary", response_model=DataSummaryOut)
def data_summary(session: Session = Depends(get_session)) -> dict:
    latest_runs = session.execute(
        select(SyncRun).order_by(SyncRun.started_at.desc()).limit(5)
    ).scalars()
    return {
        "teams": session.execute(select(func.count()).select_from(Team)).scalar_one(),
        "team_aliases": session.execute(select(func.count()).select_from(TeamAlias)).scalar_one(),
        "players": session.execute(select(func.count()).select_from(Player)).scalar_one(),
        "active_players": session.execute(
            select(func.count()).select_from(Player).where(Player.is_active.is_(True))
        ).scalar_one(),
        "player_aliases": session.execute(select(func.count()).select_from(PlayerAlias)).scalar_one(),
        "latest_sync_runs": list(latest_runs),
    }


@app.get("/admin/api/stats-context")
def stats_context(session: Session = Depends(get_session)) -> dict:
    season = current_nba_season()
    season_types = list(session.execute(
        select(PlayerStatSummary.season_type)
        .where(
            PlayerStatSummary.scope == "season",
            PlayerStatSummary.season_id == season,
        )
        .distinct()
    ).scalars())
    if "Regular Season" not in season_types:
        season_types.insert(0, "Regular Season")
    season_types = [item for item in ["Regular Season", "Playoffs"] if item in season_types]
    return {
        "current_season": season,
        "stat_scopes": [
            {"value": "season", "label": f"{season} 赛季"},
            {"value": "career", "label": "生涯"},
        ],
        "season_types": [
            {"value": item, "label": "季后赛" if item == "Playoffs" else "常规赛"}
            for item in season_types
            if item in {"Regular Season", "Playoffs"}
        ],
        "per_note": "NBA 官方 stats 接口未提供 PER 字段，当前同步 PIE 作为官方高阶指标，PER 保留为空。",
    }


@app.get("/teams", response_model=list[TeamOut])
def list_teams(
    search: Optional[str] = Query(default=None),
    session: Session = Depends(get_session),
) -> list[Team]:
    stmt = select(Team).options(selectinload(Team.aliases)).order_by(Team.abbreviation)
    if search:
        pattern = f"%{search}%"
        stmt = (
            stmt.join(TeamAlias, isouter=True)
            .where(
                or_(
                    Team.full_name.ilike(pattern),
                    Team.abbreviation.ilike(pattern),
                    Team.chinese_name.ilike(pattern),
                    TeamAlias.alias.ilike(pattern),
                )
            )
            .distinct()
        )
    return list(session.execute(stmt).scalars())


@app.get("/players", response_model=list[PlayerOut])
def list_players(
    active_only: bool = Query(default=True),
    search: Optional[str] = Query(default=None),
    limit: int = Query(default=50, ge=1, le=500),
    session: Session = Depends(get_session),
) -> list[Player]:
    stmt = select(Player).options(selectinload(Player.aliases)).order_by(Player.full_name).limit(limit)
    if active_only:
        stmt = stmt.where(Player.is_active.is_(True))
    if search:
        pattern = f"%{search}%"
        stmt = (
            stmt.join(PlayerAlias, isouter=True)
            .where(
                or_(
                    Player.full_name.ilike(pattern),
                    Player.chinese_name.ilike(pattern),
                    PlayerAlias.alias.ilike(pattern),
                )
            )
            .distinct()
        )
    return list(session.execute(stmt).scalars())


def _admin_player_out(player: Player, selected_stats: Optional[PlayerStatSummary] = None) -> AdminPlayerOut:
    team = player.current_team
    return AdminPlayerOut(
        nba_player_id=player.nba_player_id,
        full_name=player.full_name,
        first_name=player.first_name,
        last_name=player.last_name,
        chinese_name=player.chinese_name,
        is_active=player.is_active,
        current_team_nba_id=team.nba_team_id if team else None,
        current_team_abbreviation=team.abbreviation if team else None,
        current_team_name=team.full_name if team else None,
        position=player.position,
        height=player.height,
        weight=player.weight,
        birth_date=player.birth_date,
        country=player.country,
        school=player.school,
        last_affiliation=player.last_affiliation,
        jersey=player.jersey,
        roster_status=player.roster_status,
        season_exp=player.season_exp,
        from_year=player.from_year,
        to_year=player.to_year,
        draft_year=player.draft_year,
        draft_round=player.draft_round,
        draft_number=player.draft_number,
        player_slug=player.player_slug,
        player_code=player.player_code,
        aliases=player.aliases,
        selected_stats=selected_stats,
    )


@app.get("/admin/api/teams", response_model=list[TeamOut])
def admin_list_teams(session: Session = Depends(get_session)) -> list[Team]:
    stmt = select(Team).options(selectinload(Team.aliases)).order_by(Team.abbreviation)
    return list(session.execute(stmt).scalars())


@app.post("/admin/api/teams", response_model=TeamOut)
def admin_create_team(
    payload: TeamCreate,
    session: Session = Depends(get_session),
) -> Team:
    existing = session.execute(select(Team).where(Team.nba_team_id == payload.nba_team_id)).scalar_one_or_none()
    if existing is not None:
        raise HTTPException(status_code=409, detail="Team with this NBA ID already exists")
    abbreviation_exists = session.execute(
        select(Team).where(Team.abbreviation == payload.abbreviation)
    ).scalar_one_or_none()
    if abbreviation_exists is not None:
        raise HTTPException(status_code=409, detail="Team with this abbreviation already exists")

    data = payload.model_dump(exclude={"aliases"})
    team = Team(**data)
    session.add(team)
    session.flush()
    for alias in payload.aliases or []:
        name = alias.alias.strip()
        if name:
            team.aliases.append(TeamAlias(alias=name, language=alias.language, alias_type=alias.alias_type))
    session.commit()
    return session.execute(
        select(Team).options(selectinload(Team.aliases)).where(Team.nba_team_id == payload.nba_team_id)
    ).scalar_one()


@app.patch("/admin/api/teams/{nba_team_id}", response_model=TeamOut)
def admin_update_team(
    nba_team_id: int,
    payload: TeamUpdate,
    session: Session = Depends(get_session),
) -> Team:
    team = session.execute(
        select(Team).options(selectinload(Team.aliases)).where(Team.nba_team_id == nba_team_id)
    ).scalar_one_or_none()
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")

    updates = payload.model_dump(exclude_unset=True)
    aliases = updates.pop("aliases", None)
    updates.pop("nba_team_id", None)
    for field, value in updates.items():
        if field in {"full_name", "abbreviation"} and value is None:
            continue
        setattr(team, field, value)
    if aliases is not None:
        session.execute(delete(TeamAlias).where(TeamAlias.team_id == team.id))
        team.aliases = []
        session.flush()
        seen_aliases = set()
        for alias in aliases:
            name = alias["alias"].strip()
            if not name or name in seen_aliases:
                continue
            seen_aliases.add(name)
            team.aliases.append(
                TeamAlias(alias=name, language=alias["language"], alias_type=alias["alias_type"])
            )
    session.commit()
    return session.execute(
        select(Team).options(selectinload(Team.aliases)).where(Team.nba_team_id == nba_team_id)
    ).scalar_one()


@app.get("/admin/api/teams/{nba_team_id}/stats", response_model=Optional[TeamStatOut])
def admin_get_team_stats(
    nba_team_id: int,
    stat_season: Optional[str] = Query(default=None),
    season_type: str = Query(default="Regular Season", pattern="^(Regular Season|Playoffs)$"),
    session: Session = Depends(get_session),
) -> Optional[TeamStatSummary]:
    team = session.execute(select(Team).where(Team.nba_team_id == nba_team_id)).scalar_one_or_none()
    if team is None:
        raise HTTPException(status_code=404, detail="Team not found")
    season = stat_season or current_nba_season()
    return session.execute(
        _selected_team_stats_stmt(season, season_type).where(TeamStatSummary.nba_team_id == nba_team_id)
    ).scalar_one_or_none()


@app.get("/admin/api/players", response_model=list[AdminPlayerOut])
def admin_list_players(
    team_nba_id: Optional[int] = Query(default=None),
    active_only: bool = Query(default=True),
    search: Optional[str] = Query(default=None),
    stat_scope: str = Query(default="season", pattern="^(season|career)$"),
    stat_season: Optional[str] = Query(default=None),
    season_type: str = Query(default="Regular Season", pattern="^(Regular Season|Playoffs)$"),
    limit: int = Query(default=300, ge=1, le=1000),
    session: Session = Depends(get_session),
) -> list[AdminPlayerOut]:
    stmt = (
        select(Player)
        .options(selectinload(Player.aliases), selectinload(Player.current_team))
        .order_by(Player.jersey, Player.full_name)
        .limit(limit)
    )
    if active_only:
        stmt = stmt.where(Player.is_active.is_(True))
    if team_nba_id:
        team = session.execute(select(Team).where(Team.nba_team_id == team_nba_id)).scalar_one_or_none()
        if team is None:
            raise HTTPException(status_code=404, detail="Team not found")
        stmt = stmt.where(Player.current_team_id == team.id)
    if search:
        pattern = f"%{search}%"
        stmt = (
            stmt.join(PlayerAlias, isouter=True)
            .where(
                or_(
                    Player.full_name.ilike(pattern),
                    Player.first_name.ilike(pattern),
                    Player.last_name.ilike(pattern),
                    Player.chinese_name.ilike(pattern),
                    PlayerAlias.alias.ilike(pattern),
                )
            )
            .distinct()
        )
    players = list(session.execute(stmt).scalars())
    season = stat_season or current_nba_season()
    stats_by_player = {
        stat.nba_player_id: stat
        for stat in session.execute(
            _selected_stats_stmt(stat_scope, season, season_type).where(
                PlayerStatSummary.nba_player_id.in_([player.nba_player_id for player in players] or [-1])
            )
        ).scalars()
    }
    return [_admin_player_out(player, stats_by_player.get(player.nba_player_id)) for player in players]


@app.get("/admin/api/players/{nba_player_id}/draft-combine-anthro", response_model=Optional[DraftCombineAnthroOut])
def admin_get_player_draft_combine_anthro(
    nba_player_id: int,
    session: Session = Depends(get_session),
) -> Optional[DraftCombineAnthro]:
    stmt = (
        select(DraftCombineAnthro)
        .where(DraftCombineAnthro.nba_player_id == nba_player_id)
        .order_by(DraftCombineAnthro.season_year.desc())
        .limit(1)
    )
    return session.execute(stmt).scalar_one_or_none()


@app.get("/admin/api/players/{nba_player_id}/stats", response_model=PlayerStatBundleOut)
def admin_get_player_stats(
    nba_player_id: int,
    stat_scope: str = Query(default="season", pattern="^(season|career)$"),
    stat_season: Optional[str] = Query(default=None),
    season_type: str = Query(default="Regular Season", pattern="^(Regular Season|Playoffs)$"),
    session: Session = Depends(get_session),
) -> dict:
    player = session.execute(select(Player).where(Player.nba_player_id == nba_player_id)).scalar_one_or_none()
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")
    season = stat_season or current_nba_season()
    selected = session.execute(
        _selected_stats_stmt(stat_scope, season, season_type).where(PlayerStatSummary.nba_player_id == nba_player_id)
    ).scalar_one_or_none()
    career = session.execute(
        _selected_stats_stmt("career", season).where(PlayerStatSummary.nba_player_id == nba_player_id)
    ).scalar_one_or_none()
    seasons = list(session.execute(
        select(PlayerSeasonStat)
        .where(PlayerSeasonStat.nba_player_id == nba_player_id)
        .where(PlayerSeasonStat.season_type == season_type)
        .order_by(PlayerSeasonStat.season_id.desc())
    ).scalars())
    return {"selected": selected, "career": career, "seasons": seasons}


@app.patch("/admin/api/players/{nba_player_id}", response_model=AdminPlayerOut)
def admin_update_player(
    nba_player_id: int,
    payload: PlayerUpdate,
    session: Session = Depends(get_session),
) -> AdminPlayerOut:
    player = session.execute(
        select(Player)
        .options(selectinload(Player.aliases), selectinload(Player.current_team))
        .where(Player.nba_player_id == nba_player_id)
    ).scalar_one_or_none()
    if player is None:
        raise HTTPException(status_code=404, detail="Player not found")

    updates = payload.model_dump(exclude_unset=True)
    current_team_nba_id = updates.pop("current_team_nba_id", None)
    aliases = updates.pop("aliases", None)
    if "current_team_nba_id" in payload.model_fields_set:
        if current_team_nba_id is None:
            player.current_team_id = None
        else:
            team = session.execute(select(Team).where(Team.nba_team_id == current_team_nba_id)).scalar_one_or_none()
            if team is None:
                raise HTTPException(status_code=400, detail="Target team not found")
            player.current_team_id = team.id

    for field, value in updates.items():
        if field == "full_name" and value is None:
            continue
        setattr(player, field, value)
    if aliases is not None:
        session.execute(delete(PlayerAlias).where(PlayerAlias.player_id == player.id))
        player.aliases = []
        session.flush()
        seen_aliases = set()
        for alias in aliases:
            name = alias["alias"].strip()
            if not name or name in seen_aliases:
                continue
            seen_aliases.add(name)
            player.aliases.append(
                PlayerAlias(alias=name, language=alias["language"], alias_type=alias["alias_type"])
            )
    session.commit()
    player = session.execute(
        select(Player)
        .options(selectinload(Player.aliases), selectinload(Player.current_team))
        .where(Player.nba_player_id == nba_player_id)
    ).scalar_one()
    return _admin_player_out(player)


@app.get("/sync-runs", response_model=list[SyncRunOut])
def list_sync_runs(session: Session = Depends(get_session)) -> list[SyncRun]:
    stmt = select(SyncRun).order_by(SyncRun.started_at.desc()).limit(50)
    return list(session.execute(stmt).scalars())


@app.get("/admin/api/sync-tasks")
def list_sync_tasks(session: Session = Depends(get_session)) -> list[dict]:
    runs = session.execute(select(SyncRun).order_by(SyncRun.started_at.desc()).limit(200)).scalars()
    latest_by_job = {}
    for run in runs:
        latest_by_job.setdefault(run.job_name, run)
    return [_task_with_latest_run(task, latest_by_job) for task in SYNC_TASKS]


@app.post("/admin/api/sync-tasks/{task_id}/run")
def run_sync_task(task_id: str, session: Session = Depends(get_session)) -> dict:
    task = next((item for item in SYNC_TASKS if item["id"] == task_id), None)
    if task is None:
        raise HTTPException(status_code=404, detail="Sync task not found")
    if not task["enabled"]:
        raise HTTPException(status_code=409, detail="This sync task is planned but not wired to database tables yet")

    rows = 0
    messages = []
    try:
        if task_id == "teams-core":
            rows = sync_teams(session)
        elif task_id == "players-core":
            rows = sync_players(session)
        elif task_id == "active-player-profiles":
            rows, failed = sync_player_profiles(session, active_only=True, delay_seconds=0.25)
            messages.append(f"failed={failed}")
        elif task_id == "active-draft-anthro":
            rows, failed = sync_draft_combine_anthro(
                session,
                start_year=2003,
                end_year=_draft_combine_end_year(),
                active_only=True,
                delay_seconds=0.25,
            )
            messages.append(f"failed_seasons={failed}")
        elif task_id == "player-season-stats":
            rows = sync_player_season_stats(session, season=current_nba_season())
            messages.append(f"season={current_nba_season()}; PER unavailable, PIE stored")
        elif task_id == "player-career-stats":
            rows, failed = sync_player_career_stats(session, active_only=True, delay_seconds=0.25)
            messages.append(f"failed={failed}; career advanced TS%/USG% unavailable from PlayerCareerStats")
        elif task_id == "team-advanced-stats":
            rows = sync_team_advanced_stats(session, season=current_nba_season())
            messages.append(f"season={current_nba_season()}; team advanced ratings stored")
        elif task_id == "rookie-foundation":
            team_rows = sync_players(session)
            profile_rows, profile_failed = sync_player_profiles(session, active_only=True, delay_seconds=0.25)
            anthro_rows, anthro_failed = sync_draft_combine_anthro(
                session,
                start_year=max(2003, _draft_combine_end_year() - 3),
                end_year=_draft_combine_end_year(),
                active_only=True,
                delay_seconds=0.25,
            )
            rows = team_rows + profile_rows + anthro_rows
            messages.append(
                f"players={team_rows}; profiles={profile_rows}, profile_failed={profile_failed}; "
                f"anthro={anthro_rows}, anthro_failed_seasons={anthro_failed}"
            )
        else:
            raise HTTPException(status_code=409, detail="This sync task is not implemented")
        session.commit()
    except HTTPException:
        session.rollback()
        raise
    except Exception as exc:
        session.rollback()
        raise HTTPException(status_code=500, detail=str(exc)) from exc

    latest_runs = session.execute(
        select(SyncRun)
        .where(SyncRun.job_name.in_(task["job_names"]))
        .order_by(SyncRun.started_at.desc())
        .limit(5)
    ).scalars()
    return {
        "task_id": task_id,
        "status": "success",
        "rows_upserted": rows,
        "message": "; ".join(messages),
        "latest_runs": [_sync_run_payload(run) for run in latest_runs],
    }
