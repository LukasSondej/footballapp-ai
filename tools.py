import os
import psycopg
from psycopg.rows import dict_row
from dotenv import load_dotenv

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")


def get_team_players(team_name: str) -> list[dict]:
    query = """
        SELECT p.name, p."lastName"
        FROM "Player" p
        JOIN "Team" t ON t.id = p."teamId"
        WHERE t.name ILIKE %s
        ORDER BY p."lastName"
    """
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        return conn.execute(query, (team_name,)).fetchall()


def get_recent_matches(team_name: str, limit: int = 5) -> list[dict]:
    query = """
        SELECT m.date, m.place, t1.name AS team1, t2.name AS team2,
               m."team1Score", m."team2Score"
        FROM "Match" m
        JOIN "Team" t1 ON t1.id = m."team1Id"
        JOIN "Team" t2 ON t2.id = m."team2Id"
        WHERE t1.name ILIKE %s OR t2.name ILIKE %s
        ORDER BY m.date DESC
        LIMIT %s
    """
    with psycopg.connect(DATABASE_URL, row_factory=dict_row) as conn:
        rows = conn.execute(query, (team_name, team_name, limit)).fetchall()
    for row in rows:
               row["date"] = str(row["date"])
    return rows


def get_team_stats(team_name: str) -> dict:
    matches = get_recent_matches(team_name, limit=1000)
    stats = {"team": team_name, "played": 0, "wins": 0, "draws": 0,
             "losses": 0, "goals_for": 0, "goals_against": 0}
    for m in matches:
        if m["team1"].lower() == team_name.lower():
            scored, conceded = m["team1Score"], m["team2Score"]
        else:
            scored, conceded = m["team2Score"], m["team1Score"]
        stats["played"] += 1
        stats["goals_for"] += scored
        stats["goals_against"] += conceded
        if scored > conceded:
            stats["wins"] += 1
        elif scored == conceded:
            stats["draws"] += 1
        else:
            stats["losses"] += 1
    return stats



def count_players(team_name: str) -> dict:
    players = get_team_players(team_name)
    return {"team": team_name, "players": len(players)}




