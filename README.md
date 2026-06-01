# HoopLens

私有化 NBA 篮球数据分析平台。当前阶段先建设数据底座：球队、球员、别名与同步记录。

## 本地启动

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install ".[dev]"
cp .env.example .env
hooplens init-db
hooplens sync-teams
hooplens sync-players
hooplens sync-player-profiles
uvicorn hooplens.web:app --reload
```

默认数据库是 `data/hooplens.db`。后续如果切 PostgreSQL，只需要修改 `.env` 中的 `DATABASE_URL`。

## 当前命令

```bash
hooplens init-db
hooplens sync-teams
hooplens sync-players
hooplens sync-player-profiles
hooplens import-aliases path/to/aliases.csv
```

`import-aliases` CSV 格式：

```csv
entity_type,official_id,alias,language,alias_type
player,2544,老詹,zh,nickname
team,1610612747,湖人,zh,common
```

## API

启动后访问：

- `GET /health`
- `GET /teams`
- `GET /players?active_only=true&search=james`
- `GET /sync-runs`
