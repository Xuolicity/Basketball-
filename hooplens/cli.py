import argparse
import csv
from pathlib import Path

from hooplens.db import init_db, session_scope
from hooplens.sync import (
    import_aliases,
    sync_draft_combine_anthro,
    sync_player_career_stats,
    sync_player_profiles,
    sync_player_season_stats,
    sync_players,
    sync_team_advanced_stats,
    sync_teams,
)


def main() -> None:
    parser = argparse.ArgumentParser(prog="hooplens")
    subparsers = parser.add_subparsers(dest="command", required=True)
    subparsers.add_parser("init-db")
    subparsers.add_parser("sync-teams")
    subparsers.add_parser("sync-players")
    profiles_parser = subparsers.add_parser("sync-player-profiles")
    profiles_parser.add_argument("--all", action="store_true", help="Sync all players instead of active players only.")
    profiles_parser.add_argument("--limit", type=int, default=None)
    profiles_parser.add_argument("--delay", type=float, default=0.6)
    combine_parser = subparsers.add_parser("sync-draft-combine-anthro")
    combine_parser.add_argument("--start-year", type=int, default=2000)
    combine_parser.add_argument("--end-year", type=int, default=None)
    combine_parser.add_argument("--all", action="store_true", help="Sync rows matching all players instead of active players only.")
    combine_parser.add_argument("--delay", type=float, default=0.4)
    season_stats_parser = subparsers.add_parser("sync-player-season-stats")
    season_stats_parser.add_argument("--season", default=None)
    season_stats_parser.add_argument("--season-type", default="Regular Season")
    team_stats_parser = subparsers.add_parser("sync-team-advanced-stats")
    team_stats_parser.add_argument("--season", default=None)
    team_stats_parser.add_argument("--season-type", default="Regular Season")
    career_stats_parser = subparsers.add_parser("sync-player-career-stats")
    career_stats_parser.add_argument("--all", action="store_true", help="Sync all players instead of active players only.")
    career_stats_parser.add_argument("--limit", type=int, default=None)
    career_stats_parser.add_argument("--delay", type=float, default=0.4)
    import_parser = subparsers.add_parser("import-aliases")
    import_parser.add_argument("csv_path")

    args = parser.parse_args()

    if args.command == "init-db":
        init_db()
        print("Database tables are ready.")
        return

    if args.command == "sync-teams":
        init_db()
        with session_scope() as session:
            rows = sync_teams(session)
        print(f"Synced {rows} teams.")
        return

    if args.command == "sync-players":
        init_db()
        with session_scope() as session:
            rows = sync_players(session)
        print(f"Synced {rows} players.")
        return

    if args.command == "sync-player-profiles":
        init_db()
        with session_scope() as session:
            rows, failed = sync_player_profiles(
                session,
                active_only=not args.all,
                limit=args.limit,
                delay_seconds=args.delay,
            )
        print(f"Synced {rows} player profiles. Failed: {failed}.")
        return

    if args.command == "sync-draft-combine-anthro":
        init_db()
        with session_scope() as session:
            rows, failed = sync_draft_combine_anthro(
                session,
                start_year=args.start_year,
                end_year=args.end_year,
                active_only=not args.all,
                delay_seconds=args.delay,
            )
        print(f"Synced {rows} draft combine anthro rows. Failed seasons: {failed}.")
        return

    if args.command == "sync-player-season-stats":
        init_db()
        with session_scope() as session:
            rows = sync_player_season_stats(
                session,
                season=args.season,
                season_type=args.season_type,
            )
        print(f"Synced {rows} player season stat rows.")
        return

    if args.command == "sync-team-advanced-stats":
        init_db()
        with session_scope() as session:
            rows = sync_team_advanced_stats(
                session,
                season=args.season,
                season_type=args.season_type,
            )
        print(f"Synced {rows} team advanced stat rows.")
        return

    if args.command == "sync-player-career-stats":
        init_db()
        with session_scope() as session:
            rows, failed = sync_player_career_stats(
                session,
                active_only=not args.all,
                limit=args.limit,
                delay_seconds=args.delay,
            )
        print(f"Synced {rows} player career stat rows. Failed: {failed}.")
        return

    if args.command == "import-aliases":
        init_db()
        path = Path(args.csv_path)
        with path.open(newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        with session_scope() as session:
            imported = import_aliases(session, rows)
        print(f"Imported {imported} aliases.")
        return


if __name__ == "__main__":
    main()
