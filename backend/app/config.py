from functools import lru_cache
from os import getenv


class Settings:
    app_name: str = getenv("APP_NAME", "PersonaAI API")
    app_env: str = getenv("APP_ENV", "development")
    frontend_origin: str = getenv("FRONTEND_ORIGIN", "http://localhost:3000")
    github_token: str = getenv("GITHUB_TOKEN", "")
    notion_token: str = getenv("NOTION_TOKEN", "")


@lru_cache
def get_settings() -> Settings:
    return Settings()

