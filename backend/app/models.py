from typing import Literal

from pydantic import BaseModel, Field


Role = Literal[
    "Student",
    "Software Engineer",
    "Designer",
    "Freelancer",
    "Data Scientist",
]

Mode = Literal["developer", "recruiter", "minimal"]


class GenerateRequest(BaseModel):
    github_url: str = ""
    notion_url: str = ""
    role: Role = "Software Engineer"
    resume_link: str = ""


class Profile(BaseModel):
    name: str
    headline: str
    location: str
    role: Role
    avatar_seed: str
    open_to_work: bool = True


class ProjectCard(BaseModel):
    name: str
    description: str
    tech_stack: list[str]
    impact_label: str
    score: int
    url: str = ""


class GithubInsights(BaseModel):
    top_repositories: list[ProjectCard]
    languages: list[str]
    contribution_highlight: str
    impact_summary: str
    hidden_gem: str


class SkillGroup(BaseModel):
    category: str
    items: list[str]


class ResumeEnhancement(BaseModel):
    original: list[str]
    enhanced: list[str]


class TimelineItem(BaseModel):
    title: str
    period: str
    detail: str


class ScoreCard(BaseModel):
    clarity: int = Field(ge=0, le=100)
    impact: int = Field(ge=0, le=100)
    completeness: int = Field(ge=0, le=100)


class ModeView(BaseModel):
    title: str
    summary: str
    visible_sections: list[str]


class PersonaResponse(BaseModel):
    profile: Profile
    story: str
    github_insights: GithubInsights
    projects: list[ProjectCard]
    skills: list[SkillGroup]
    resume_enhancement: ResumeEnhancement
    timeline: list[TimelineItem]
    scores: ScoreCard
    dev_dna: dict[str, int]
    mode_views: dict[Mode, ModeView]
    current_mode: Mode = "developer"
    pitch: str
    source_status: dict[str, str]


class ModeRequest(BaseModel):
    persona: PersonaResponse
    mode: Mode


class StoryRequest(BaseModel):
    persona: PersonaResponse


class StoryResponse(BaseModel):
    story: str

