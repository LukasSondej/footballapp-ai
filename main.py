from dotenv import load_dotenv
from typing import Literal
from fastapi import FastAPI
from pydantic import BaseModel
from ai import ask_claude
from fastapi.middleware.cors import CORSMiddleware
from datetime import date
from fastapi import HTTPException
from pydantic import Field
load_dotenv()

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "https://football-app-sondej.netlify.app"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/health")
def health():
    return {"status": "ok"}

class ChatMessage(BaseModel):
    role: Literal["user", "assistant"]
    text: str = Field(max_length=5000)

class AskRequest(BaseModel):
    question: str = Field(max_length=500)
    history: list[ChatMessage] = []

DAILY_LIMIT = 50
usage = {"day": date.today(), "count": 0}

@app.post("/ask")
def ask(req: AskRequest):
    today = date.today()
    if usage["day"] != today:
        usage["day"], usage["count"] = today, 0
    if usage["count"] >= DAILY_LIMIT:
        raise HTTPException(status_code=429, detail="Dzienny limit pytań wyczerpany.")
    usage["count"] += 1
    return {"answer": ask_claude(req.question, req.history[-10:])}