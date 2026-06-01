from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from hooplens.db import Base
from hooplens.models import Player, PlayerAlias, Team, TeamAlias
from hooplens.sync import _dedupe_aliases, import_aliases


def test_dedupe_aliases_keeps_first_alias_type() -> None:
    aliases = _dedupe_aliases(
        [
            ("Bol Bol", "en", "official"),
            ("Bol", "en", "first_name"),
            ("Bol", "en", "last_name"),
            ("", "en", "empty"),
        ]
    )
    assert aliases == [("Bol Bol", "en", "official"), ("Bol", "en", "first_name")]


def test_import_aliases_updates_chinese_name() -> None:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine, future=True)
    with Session.begin() as session:
        session.add(Team(nba_team_id=1610612747, abbreviation="LAL", full_name="Los Angeles Lakers"))
        session.add(Player(nba_player_id=2544, full_name="LeBron James", is_active=True))

    rows = [
        {
            "entity_type": "player",
            "official_id": "2544",
            "alias": "老詹",
            "language": "zh",
            "alias_type": "common",
        },
        {
            "entity_type": "team",
            "official_id": "1610612747",
            "alias": "湖人",
            "language": "zh",
            "alias_type": "common",
        },
    ]

    with Session.begin() as session:
        assert import_aliases(session, rows) == 2

    with Session() as session:
        player = session.execute(select(Player).where(Player.nba_player_id == 2544)).scalar_one()
        team = session.execute(select(Team).where(Team.nba_team_id == 1610612747)).scalar_one()
        assert player.chinese_name == "老詹"
        assert team.chinese_name == "湖人"
        assert session.execute(select(PlayerAlias)).scalar_one().alias == "老詹"
        assert session.execute(select(TeamAlias)).scalar_one().alias == "湖人"
