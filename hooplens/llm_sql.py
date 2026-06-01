import json
import re
from dataclasses import dataclass
from typing import Any, Optional

import httpx
from sqlalchemy import text
from sqlalchemy.orm import Session

from hooplens.config import Settings


MAX_MODEL_ROWS = 50

ALLOWED_TABLES = {
    "players",
    "player_aliases",
    "teams",
    "team_aliases",
    "player_stat_summaries",
    "player_season_stats",
    "team_stat_summaries",
    "draft_combine_anthro",
}

FORBIDDEN_SQL = re.compile(
    r"\b(insert|update|delete|drop|alter|create|replace|truncate|attach|detach|vacuum|pragma|reindex)\b",
    re.IGNORECASE,
)

COMMON_SCHEMA = """
公共实体表：
- players(id, nba_player_id, full_name, chinese_name, is_active, current_team_id, position, height, weight, birth_date, country, school, jersey, draft_year, draft_round, draft_number)
- player_aliases(id, player_id, alias, language, alias_type)，用 player_aliases.player_id = players.id 连接中文名/昵称
- teams(id, nba_team_id, abbreviation, full_name, chinese_name, city, nickname, conference, division, year_founded)
- team_aliases(id, team_id, alias, language, alias_type)，用 team_aliases.team_id = teams.id 连接中文队名/简称
""".strip()

SCHEMA_PROMPTS = {
    "player_ranking": f"""
{COMMON_SCHEMA}
球员汇总统计表：
- player_stat_summaries(scope, season_id, season_type, nba_player_id, player_id, player_name, nba_team_id, team_abbreviation, gp, min, pts, reb, ast, stl, blk, tov, fg_pct, fg3_pct, ft_pct, ts_pct, usg_pct, pie, per)
连接建议：
- player_stat_summaries ps JOIN players p ON p.nba_player_id = ps.nba_player_id
- LEFT JOIN teams t ON t.nba_team_id = ps.nba_team_id
用途：球员排行榜、按赛季/季后赛筛选的场均数据排行。
""".strip(),
    "team_player_ranking": f"""
{COMMON_SCHEMA}
球员汇总统计表：
- player_stat_summaries(scope, season_id, season_type, nba_player_id, player_id, player_name, nba_team_id, team_abbreviation, gp, min, pts, reb, ast, stl, blk, tov, fg_pct, fg3_pct, ft_pct, ts_pct, usg_pct, pie, per)
连接建议：
- player_stat_summaries ps JOIN players p ON p.nba_player_id = ps.nba_player_id
- JOIN teams t ON t.nba_team_id = ps.nba_team_id
用途：某支球队内部的球员排行榜，例如湖人得分前三。
""".strip(),
    "player_stat_lookup": f"""
{COMMON_SCHEMA}
球员汇总统计表：
- player_stat_summaries(scope, season_id, season_type, nba_player_id, player_id, player_name, nba_team_id, team_abbreviation, gp, min, pts, reb, ast, stl, blk, tov, fg_pct, fg3_pct, ft_pct, ts_pct, usg_pct, pie, per)
静态天赋表：
- draft_combine_anthro(season_year, nba_player_id, player_name, position, height_wo_shoes, height_w_shoes, weight, wingspan, standing_reach, body_fat_pct, hand_length, hand_width)
用途：单个球员的赛季/生涯指标、基础信息、静态天赋查询。
""".strip(),
    "team_stat_lookup": f"""
{COMMON_SCHEMA}
球队汇总统计表：
- team_stat_summaries(season_id, season_type, nba_team_id, team_id, team_name, team_abbreviation, gp, w, l, w_pct, pts, reb, ast, blk, fg_pct, fg3_pct, ft_pct, off_rating, def_rating, net_rating, ast_pct, ast_ratio, oreb_pct, dreb_pct, reb_pct, tm_tov_pct, efg_pct, ts_pct, pace, pie)
连接建议：
- team_stat_summaries ts JOIN teams t ON t.nba_team_id = ts.nba_team_id
用途：单支球队的进攻效率、防守效率、助攻率、篮板率、胜率等。
""".strip(),
    "team_ranking": f"""
{COMMON_SCHEMA}
球队汇总统计表：
- team_stat_summaries(season_id, season_type, nba_team_id, team_id, team_name, team_abbreviation, gp, w, l, w_pct, pts, reb, ast, blk, fg_pct, fg3_pct, ft_pct, off_rating, def_rating, net_rating, ast_pct, ast_ratio, oreb_pct, dreb_pct, reb_pct, tm_tov_pct, efg_pct, ts_pct, pace, pie)
用途：球队高阶数据排行榜。防守效率越低通常越好，其他效率/命中率类通常越高越好。
""".strip(),
    "general_fallback": f"""
{COMMON_SCHEMA}
可用统计表：
- player_stat_summaries(scope, season_id, season_type, nba_player_id, player_id, player_name, nba_team_id, team_abbreviation, gp, min, pts, reb, ast, stl, blk, tov, fg_pct, fg3_pct, ft_pct, ts_pct, usg_pct, pie, per)
- team_stat_summaries(season_id, season_type, nba_team_id, team_id, team_name, team_abbreviation, gp, w, l, w_pct, pts, reb, ast, blk, fg_pct, fg3_pct, ft_pct, off_rating, def_rating, net_rating, ast_pct, ast_ratio, oreb_pct, dreb_pct, reb_pct, tm_tov_pct, efg_pct, ts_pct, pace, pie)
- draft_combine_anthro(season_year, nba_player_id, player_name, position, height_wo_shoes, height_w_shoes, weight, wingspan, standing_reach, body_fat_pct, hand_length, hand_width)
用途：本地规则未命中的复杂查询。
""".strip(),
}

METRIC_HINTS = """
指标映射：
- 得分/场均得分: pts
- 篮板/场均篮板: reb
- 助攻/场均助攻: ast
- 抢断: stl
- 盖帽: blk
- 投篮命中率: fg_pct
- 三分命中率: fg3_pct
- 罚球命中率: ft_pct
- 真实命中率/TS%: ts_pct
- 使用率/USG%: usg_pct
- PIE: pie
- PER: per
- 进攻效率: off_rating
- 防守效率: def_rating
- 净效率: net_rating
- 助攻率: ast_pct
- 篮板率: reb_pct
- 胜率: w_pct
百分比字段通常以小数存储，例如 0.612 表示 61.2%。
""".strip()


@dataclass
class ModelSqlResult:
    sql: str
    explanation: str
    intent: str


def route_schema_intent(question: str, local_intent: Optional[str] = None) -> str:
    if local_intent in SCHEMA_PROMPTS and local_intent != "clarification_needed":
        return local_intent
    normalized = re.sub(r"\s+", "", question.lower())
    if any(k in normalized for k in ["静态天赋", "臂展", "手长", "手宽", "站立摸高", "裸足身高", "穿鞋身高", "体测", "wingspan", "hand", "standingreach"]):
        return "player_stat_lookup"
    has_team_metric = any(k in normalized for k in ["进攻效率", "防守效率", "净效率", "助攻率", "篮板率", "胜率", "pace", "节奏"])
    has_player_metric = any(k in normalized for k in ["得分", "篮板", "助攻", "抢断", "盖帽", "命中率", "ts", "usg", "pie", "per"])
    is_ranking = any(k in normalized for k in ["前", "top", "排名", "排行", "最高", "最多", "最好"])
    if has_team_metric and is_ranking:
        return "team_ranking"
    if has_team_metric:
        return "team_stat_lookup"
    if has_player_metric and is_ranking:
        return "player_ranking"
    if has_player_metric or any(k in normalized for k in ["生涯", "身高", "体重", "臂展", "手长", "手宽"]):
        return "player_stat_lookup"
    return "general_fallback"


def build_messages(question: str, intent: str, current_season: str) -> list[dict[str, str]]:
    schema = SCHEMA_PROMPTS.get(intent, SCHEMA_PROMPTS["general_fallback"])
    system = (
        "你是 HoopLens 的 NBA 数据库 Text-to-SQL 助手。"
        "只生成 SQLite SELECT 查询，不要修改数据。"
        "必须只使用给定表和字段。"
        "如果用户没有指定赛季，默认使用当前赛季。"
        "如果用户没有指定季后赛，默认 season_type='Regular Season'。"
        "返回 JSON，不要 Markdown，不要解释性前后缀。"
    )
    user = f"""
当前赛季：{current_season}
当前意图：{intent}

{schema}

{METRIC_HINTS}

输出格式：
{{"sql":"SELECT ... LIMIT 10","explanation":"一句中文说明"}}

硬性约束：
- SQL 必须是单条 SELECT。
- 最多返回 {MAX_MODEL_ROWS} 行；如果用户没有要求数量，LIMIT 10。
- 展示球员时优先输出 COALESCE(p.chinese_name, p.full_name) AS 球员，并可输出 p.full_name AS 英文名。
- 展示球队时优先输出 COALESCE(t.chinese_name, ts.team_name, t.full_name) AS 球队。
- 需要匹配中文名/昵称时，可以使用 aliases 表，并用 LIKE。
- 查询 draft_combine_anthro 静态天赋排行榜时，要按球员聚合，避免同一球员多条体测记录重复出现。
- 不确定时生成最接近问题的安全查询，而不是编造字段。

用户问题：{question}
""".strip()
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


def _extract_json_object(content: str) -> dict[str, Any]:
    content = content.strip()
    if content.startswith("```"):
        content = re.sub(r"^```(?:json)?\s*", "", content)
        content = re.sub(r"\s*```$", "", content)
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, re.DOTALL)
        if not match:
            raise ValueError("模型没有返回 JSON 对象")
        return json.loads(match.group(0))


def generate_sql_with_model(question: str, intent: str, settings: Settings, current_season: str) -> ModelSqlResult:
    if not settings.model_enabled:
        raise ValueError("模型开关未开启")
    if not settings.model_api_key:
        raise ValueError("尚未配置模型 API Key")
    url = settings.model_base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": settings.model_name,
        "messages": build_messages(question, intent, current_season),
        "temperature": 0,
        "max_tokens": 800,
    }
    response = httpx.post(
        url,
        headers={"Authorization": f"Bearer {settings.model_api_key}", "Content-Type": "application/json"},
        json=payload,
        timeout=settings.model_timeout_seconds,
    )
    response.raise_for_status()
    data = response.json()
    content = data["choices"][0]["message"]["content"]
    parsed = _extract_json_object(content)
    sql = validate_select_sql(str(parsed.get("sql", "")))
    explanation = str(parsed.get("explanation") or "模型已生成 SQL 并完成查询。")
    return ModelSqlResult(sql=sql, explanation=explanation, intent=intent)


def validate_select_sql(sql: str) -> str:
    cleaned = sql.strip()
    if cleaned.endswith(";"):
        cleaned = cleaned[:-1].strip()
    if not cleaned:
        raise ValueError("模型返回的 SQL 为空")
    if ";" in cleaned:
        raise ValueError("模型返回了多条 SQL，已拒绝执行")
    if not re.match(r"^\s*select\b", cleaned, re.IGNORECASE):
        raise ValueError("只允许执行 SELECT 查询")
    if FORBIDDEN_SQL.search(cleaned):
        raise ValueError("SQL 包含禁止的写入或管理语句")

    referenced = set(re.findall(r"\b(?:from|join)\s+([a-zA-Z_][a-zA-Z0-9_]*)", cleaned, re.IGNORECASE))
    unknown = {table.lower() for table in referenced if table.lower() not in ALLOWED_TABLES}
    if unknown:
        raise ValueError(f"SQL 引用了未开放的数据表：{', '.join(sorted(unknown))}")

    limit_match = re.search(r"\blimit\s+(\d+)\b", cleaned, re.IGNORECASE)
    if not limit_match:
        cleaned = f"{cleaned} LIMIT 10"
    elif int(limit_match.group(1)) > MAX_MODEL_ROWS:
        cleaned = re.sub(r"\blimit\s+\d+\b", f"LIMIT {MAX_MODEL_ROWS}", cleaned, flags=re.IGNORECASE)
    return cleaned


def execute_model_sql(session: Session, sql: str) -> tuple[list[str], list[dict[str, Any]]]:
    result = session.execute(text(sql)).mappings().all()
    rows = [{key: value for key, value in row.items()} for row in result]
    columns = list(rows[0].keys()) if rows else []
    return columns, rows
