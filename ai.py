import json
import anthropic
from dotenv import load_dotenv
from tools import get_team_players, get_recent_matches, get_team_stats, count_players

load_dotenv()
client = anthropic.Anthropic()

MODEL = "claude-haiku-5-5"

SYSTEM_PROMPT = (
    "Jesteś asystentem aplikacji FootballApp. Odpowiadasz na pytania o drużyny, "
    "zawodników i mecze wyłącznie na podstawie danych z narzędzi. "
    "Jeśli narzędzie nie zwróci danych, powiedz, że ich nie ma. "
    "Odpowiadaj krótko, w języku pytania."
    "Nie używaj formatowania Markdown, pisz zwykłym tekstem."
        "Twoje wcześniejsze odpowiedzi w historii rozmowy były oparte na danych z narzędzi, "
    "nawet jeśli wywołania narzędzi nie są w niej widoczne. Nie poprawiaj ich i nie przepraszaj za nie. "
)

TOOLS = [
    {
        "name": "get_team_players",
        "description": "Zwraca listę zawodników danej drużyny.",
        "input_schema": {
            "type": "object",
            "properties": {"team_name": {"type": "string", "description": "Nazwa drużyny"}},
            "required": ["team_name"],
        },
    },
    {
        "name": "get_recent_matches",
        "description": "Zwraca ostatnie mecze drużyny: datę, miejsce, drużyny i wynik.",
        "input_schema": {
            "type": "object",
            "properties": {
                "team_name": {"type": "string", "description": "Nazwa drużyny"},
                "limit": {"type": "integer", "description": "Ile meczów zwrócić"},
            },
            "required": ["team_name"],
        },
    },
    {
        "name": "get_team_stats",
        "description": "Zwraca bilans drużyny: mecze, wygrane, remisy, porażki, bramki.",
        "input_schema": {
            "type": "object",
            "properties": {"team_name": {"type": "string", "description": "Nazwa drużyny"}},
            "required": ["team_name"],
        },
    },
        
    {
        "name": "count_players",
        "description": "Zwraca liczbe zawodników danej drużyny.",
        "input_schema": {
            "type": "object",
            "properties": {"team_name": {"type": "string", "description": "Nazwa drużyny"}},
            "required": ["team_name"],
        },
    },
]

FUNCTIONS = {
    "get_team_players": get_team_players,
    "get_recent_matches": get_recent_matches,
    "get_team_stats": get_team_stats,
    "count_players": count_players
}


def ask_claude(question: str, history: list | None = None) -> str:
    messages = [{"role": m.role, "content": m.text} for m in (history or [])]
    while messages and messages[0]["role"] == "assistant":
        messages.pop(0)
    messages.append({"role": "user", "content": question})

    for _ in range(5):
        response = client.messages.create(
            model=MODEL,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        if response.stop_reason != "tool_use":
            return "".join(b.text for b in response.content if b.type == "text")

        messages.append({"role": "assistant", "content": response.content})

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                result = FUNCTIONS[block.name](**block.input)
                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": json.dumps(result, ensure_ascii=False),
                })
        messages.append({"role": "user", "content": tool_results})

    return "Nie udało się uzyskać odpowiedzi."