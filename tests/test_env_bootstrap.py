import os

REQUIRED = [
    "OPENROUTER_API_KEY",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
    "DATABASE_URL",
    "REDIS_URL",
]

def test_required_env_vars_documented():
    with open(".env.example", "r", encoding="utf-8") as f:
        body = f.read()
    for key in REQUIRED:
        assert f"{key}=" in body
