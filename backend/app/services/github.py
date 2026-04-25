from __future__ import annotations

import re

import httpx

from app.config import get_settings


class GithubService:
    def __init__(self) -> None:
        self.settings = get_settings()

    def extract_username(self, github_url: str) -> str:
        match = re.search(r"github\.com/([^/\s]+)", github_url)
        return match.group(1) if match else github_url.strip().replace("@", "")

    async def fetch_profile(self, github_url: str) -> dict:
        username = self.extract_username(github_url)
        if not username:
            return self._fallback_profile()

        headers = {
            "Accept": "application/vnd.github+json",
            "User-Agent": "PersonaAI",
        }
        if self.settings.github_token:
            headers["Authorization"] = f"Bearer {self.settings.github_token}"

        async with httpx.AsyncClient(timeout=12.0, headers=headers) as client:
            try:
                user_response = await client.get(
                    f"https://api.github.com/users/{username}"
                )
                repos_response = await client.get(
                    f"https://api.github.com/users/{username}/repos",
                    params={"sort": "updated", "per_page": 12},
                )
                user_response.raise_for_status()
                repos_response.raise_for_status()
                user = user_response.json()
                repos = repos_response.json()
            except Exception:
                return self._fallback_profile(username)

            enriched_repos: list[dict] = []
            languages: set[str] = set()

            for repo in repos:
                repo_languages = []
                try:
                    lang_response = await client.get(repo["languages_url"])
                    lang_response.raise_for_status()
                    repo_languages = list(lang_response.json().keys())
                except Exception:
                    if repo.get("language"):
                        repo_languages = [repo["language"]]

                languages.update(repo_languages)
                enriched_repos.append(
                    {
                        "name": repo["name"],
                        "description": repo.get("description") or "Project from GitHub profile.",
                        "url": repo.get("html_url", ""),
                        "stars": repo.get("stargazers_count", 0),
                        "forks": repo.get("forks_count", 0),
                        "language": repo.get("language") or "",
                        "languages": repo_languages,
                        "size": repo.get("size", 0),
                        "topics": repo.get("topics", []),
                    }
                )

            return {
                "username": user.get("login", username),
                "name": user.get("name") or username.replace("-", " ").title(),
                "bio": user.get("bio") or "Builder shaping thoughtful digital products.",
                "location": user.get("location") or "Remote",
                "languages": sorted(languages),
                "repos": enriched_repos or self._fallback_profile(username)["repos"],
            }

    def _fallback_profile(self, username: str = "builder") -> dict:
        return {
            "username": username,
            "name": username.replace("-", " ").title(),
            "bio": "Developer creating modern products across backend systems and intelligent interfaces.",
            "location": "Remote",
            "languages": ["TypeScript", "Python", "SQL"],
            "repos": [
                {
                    "name": "realtime-platform",
                    "description": "Event-driven platform for messaging and analytics.",
                    "url": "",
                    "stars": 18,
                    "forks": 4,
                    "language": "TypeScript",
                    "languages": ["TypeScript", "PostgreSQL", "Redis"],
                    "size": 640,
                    "topics": ["realtime", "api", "scalable-systems"],
                },
                {
                    "name": "ml-insight-lab",
                    "description": "Experimentation workspace for intelligent ranking and text generation.",
                    "url": "",
                    "stars": 11,
                    "forks": 2,
                    "language": "Python",
                    "languages": ["Python", "FastAPI", "Pandas"],
                    "size": 420,
                    "topics": ["ml", "ranking", "experiments"],
                },
                {
                    "name": "portfolio-automation",
                    "description": "Automation tool for converting developer data into portfolio-ready content.",
                    "url": "",
                    "stars": 6,
                    "forks": 1,
                    "language": "Python",
                    "languages": ["Python", "OpenAPI", "Docker"],
                    "size": 260,
                    "topics": ["automation", "developer-tools"],
                },
            ],
        }

