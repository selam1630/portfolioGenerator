from __future__ import annotations

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.models import ModeRequest, StoryRequest, StoryResponse
from app.services.github import GithubService
from app.services.notion import NotionService
from app.services.persona import PersonaService
from app.services.resume import ResumeService

settings = get_settings()
app = FastAPI(title=settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_origin, "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

github_service = GithubService()
notion_service = NotionService()
resume_service = ResumeService()
persona_service = PersonaService()


@app.get("/health")
async def health() -> dict:
    return {"status": "ok", "app": settings.app_name}


@app.post("/api/persona/generate")
async def generate_persona(
    github_url: str = Form(""),
    notion_url: str = Form(""),
    role: str = Form("Software Engineer"),
    resume_link: str = Form(""),
    resume_file: UploadFile | None = File(None),
):
    resume_bytes = await resume_file.read() if resume_file else None
    github_data = await github_service.fetch_profile(github_url)
    notion_data = await notion_service.fetch_page_summary(notion_url)
    resume_data = resume_service.extract_text(resume_bytes)

    if resume_link and not resume_data.get("text"):
        resume_data = {
            "status": "placeholder",
            "text": f"Resume link received: {resume_link}",
            "bullets": ["Resume link connected for future parsing workflow."],
        }

    return persona_service.generate(github_data, resume_data, notion_data, role)


@app.post("/api/persona/mode")
async def switch_mode(payload: ModeRequest):
    payload.persona.current_mode = payload.mode
    return payload.persona


@app.post("/api/persona/story", response_model=StoryResponse)
async def regenerate_story(payload: StoryRequest):
    return StoryResponse(story=persona_service.regenerate_story(payload.persona))

