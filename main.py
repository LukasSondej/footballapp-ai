import os
import psycopg
from dotenv import load_dotenv
from typing import Literal
from fastapi import FastAPI
from tools import get_team_players, get_recent_matches, get_team_stats
from pydantic import BaseModel
from ai import ask_claude
from fastapi.middleware.cors import CORSMiddleware
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/db-test")
def db_test():
    with psycopg.connect(DATABASE_URL) as conn:
        result = conn.execute("SELECT 1").fetchone()
    return {"db": result[0]}

from tools import get_team_players

@app.get("/test/players/{team_name}")
def test_players(team_name: str):
    return get_team_players(team_name)
@app.get("/test/matches/{team_name}")
def test_matches(team_name: str):
    return get_recent_matches(team_name)

@app.get("/test/stats/{team_name}")
def test_stats(team_name: str):
    return get_team_stats(team_name)
class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    text: str

class AskRequest(BaseModel):
    question: str
    history: list[ChatMessage] = []

@app.post("/ask")
def ask(req: AskRequest):
    return {"answer": ask_claude(req.question, req.history[-10:])}