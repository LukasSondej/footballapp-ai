# FootballApp AI

AI assistant for my [FootballApp](https://github.com/LukasSondej/FootballApp). You can ask it about teams, players and matches, and it answers using data from the app's database.

Demo: https://football-app-sondej.netlify.app (chat button in the bottom-right corner)

## How it works

The chat in FootballApp sends the question to this API. The API calls Claude with three tools:

- `get_team_players` - players of a team
- `get_recent_matches` - recent matches with scores
- `get_team_stats` - wins, draws, losses and goals

Claude picks the tool it needs, the API runs a SQL query, and Claude writes the answer from the results. The model can only use these tools, it doesn't write its own SQL.

The chat also remembers the last messages, so you can ask follow-up questions like "and how many goals did they score?".

## Tech

Python, FastAPI, Claude API (tool use), PostgreSQL, Docker, Fly.io

## Run locally

    pip install -r requirements.txt
    uvicorn main:app --reload
    python -m pytest

Needs a `.env` file with `DATABASE_URL` and `ANTHROPIC_API_KEY`.
