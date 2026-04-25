from __future__ import annotations

import random
import re

from app.models import (
    GithubInsights,
    ModeView,
    PersonaResponse,
    Profile,
    ProjectCard,
    ResumeEnhancement,
    ScoreCard,
    SkillGroup,
    TimelineItem,
)


TECH_BUCKETS = {
    "Frontend": ["React", "Next.js", "TypeScript", "JavaScript", "Tailwind", "CSS"],
    "Backend": ["Python", "FastAPI", "Node.js", "PostgreSQL", "Redis", "SQL", "Go"],
    "AI": ["PyTorch", "TensorFlow", "Pandas", "scikit-learn", "OpenAI", "LangChain"],
    "Tools": ["Docker", "GitHub Actions", "AWS", "Vercel", "Linux", "CI/CD"],
}


class PersonaService:
    def generate(
        self,
        github_data: dict,
        resume_data: dict,
        notion_data: dict,
        role: str,
    ) -> PersonaResponse:
        projects = self._rank_projects(github_data.get("repos", []))
        languages = github_data.get("languages", []) or self._collect_languages(projects)
        skills = self._build_skills(languages, resume_data.get("text", ""), notion_data.get("content", ""))
        dev_dna = self._build_dev_dna(skills)
        primary_focus = max(dev_dna, key=dev_dna.get) if dev_dna else "Backend"
        headline = self._headline(role, primary_focus, languages)
        story = self._story(github_data, resume_data, notion_data, role, primary_focus)
        timeline = self._timeline(github_data, resume_data, notion_data)
        resume_enhancement = self._resume_enhancement(resume_data.get("bullets", []), primary_focus)
        github_insights = self._github_insights(projects, languages, primary_focus)
        scores = self._scores(github_data, resume_data, notion_data, projects)
        pitch = self._pitch(github_data.get("name", "This builder"), headline, primary_focus)

        return PersonaResponse(
            profile=Profile(
                name=github_data.get("name", "PersonaAI User"),
                headline=headline,
                location=github_data.get("location") or "Remote",
                role=role,
                avatar_seed=github_data.get("username", "personaai-user"),
            ),
            story=story,
            github_insights=github_insights,
            projects=projects,
            skills=skills,
            resume_enhancement=resume_enhancement,
            timeline=timeline,
            scores=scores,
            dev_dna=dev_dna,
            mode_views=self._mode_views(story, projects),
            pitch=pitch,
            source_status={
                "github": "connected" if github_data.get("repos") else "placeholder",
                "resume": resume_data.get("status", "not_provided"),
                "notion": notion_data.get("status", "not_provided"),
            },
        )

    def regenerate_story(self, persona: PersonaResponse) -> str:
        options = [
            f"{persona.profile.name} brings a calm systems mindset to product building, combining technical depth with an instinct for clear execution and user impact.",
            f"With a portfolio centered on practical engineering and visible outcomes, {persona.profile.name} stands out as a builder who can translate complexity into reliable product experiences.",
            f"{persona.profile.name} blends execution, curiosity, and product awareness into a personal brand that feels both technically credible and immediately recruiter-friendly.",
        ]
        return random.choice(options)

    def _rank_projects(self, repos: list[dict]) -> list[ProjectCard]:
        ranked: list[ProjectCard] = []
        for repo in repos:
            tech_stack = repo.get("languages") or []
            if not tech_stack and repo.get("language"):
                tech_stack = [repo["language"]]
            tech_stack = [item for item in tech_stack if item]
            score = min(
                98,
                40
                + repo.get("stars", 0) * 3
                + repo.get("forks", 0) * 2
                + len(tech_stack) * 6
                + min(repo.get("size", 0) // 60, 20),
            )
            impact_label = "Production-ready" if score >= 75 else "High impact" if score >= 60 else "Prototype"
            description = repo.get("description") or "A focused project demonstrating real product thinking."
            if tech_stack:
                description = f"{description.rstrip('.')} Built with {', '.join(tech_stack[:3])}."
            ranked.append(
                ProjectCard(
                    name=repo.get("name", "untitled-project"),
                    description=description,
                    tech_stack=tech_stack[:5],
                    impact_label=impact_label,
                    score=score,
                    url=repo.get("url", ""),
                )
            )

        ranked.sort(key=lambda project: project.score, reverse=True)
        return ranked[:6]

    def _collect_languages(self, projects: list[ProjectCard]) -> list[str]:
        languages: list[str] = []
        for project in projects:
            languages.extend(project.tech_stack)
        return sorted(set(languages))

    def _build_skills(self, languages: list[str], resume_text: str, notion_text: str) -> list[SkillGroup]:
        combined_text = f"{resume_text}\n{notion_text}\n{' '.join(languages)}"
        found_groups: list[SkillGroup] = []
        for category, keywords in TECH_BUCKETS.items():
            matched = [
                keyword
                for keyword in keywords
                if re.search(rf"\b{re.escape(keyword)}\b", combined_text, re.IGNORECASE)
            ]
            if matched:
                found_groups.append(SkillGroup(category=category, items=sorted(set(matched))))

        if not found_groups:
            found_groups = [
                SkillGroup(category="Backend", items=["Python", "FastAPI"]),
                SkillGroup(category="Frontend", items=["Next.js", "TypeScript"]),
            ]
        return found_groups

    def _build_dev_dna(self, skills: list[SkillGroup]) -> dict[str, int]:
        buckets = {"Backend": 20, "Frontend": 20, "AI": 20, "Tools": 20}
        total = 0
        for skill_group in skills:
            weight = 18 + len(skill_group.items) * 8
            buckets[skill_group.category] = weight
            total += weight

        if total == 0:
            return {key: 25 for key in buckets}

        normalized = {
            key: round((value / sum(buckets.values())) * 100)
            for key, value in buckets.items()
        }
        drift = 100 - sum(normalized.values())
        normalized["Backend"] += drift
        return normalized

    def _headline(self, role: str, primary_focus: str, languages: list[str]) -> str:
        top_stack = ", ".join(languages[:2]) if languages else "modern developer tools"
        if role == "Data Scientist":
            return f"AI-driven builder turning data systems and product ideas into recruiter-ready outcomes"
        if role == "Designer":
            return f"Design-minded technologist shaping polished digital experiences with {top_stack}"
        if role == "Freelancer":
            return f"Independent product builder delivering high-trust solutions across {top_stack}"
        if role == "Student":
            return f"Emerging {primary_focus.lower()} engineer building ambitious products with {top_stack}"
        return f"{primary_focus} engineer building scalable products with {top_stack}"

    def _story(
        self,
        github_data: dict,
        resume_data: dict,
        notion_data: dict,
        role: str,
        primary_focus: str,
    ) -> str:
        bio = github_data.get("bio", "A thoughtful builder with strong product instincts.")
        resume_text = resume_data.get("text", "")
        notion_text = notion_data.get("content", "")
        supporting_signal = notion_text[:160] or resume_text[:160] or "Their work shows consistent curiosity, execution, and technical range."
        return (
            f"{github_data.get('name', 'This developer')} is a {role.lower()} with a strong bias toward {primary_focus.lower()} craft. "
            f"{bio} Across code, experience, and written thinking, the pattern is clear: they like turning complex ideas into usable systems. "
            f"{supporting_signal.strip()} This portfolio reframes that fragmented history into a single recruiter-ready story focused on impact, technical depth, and momentum."
        )

    def _timeline(self, github_data: dict, resume_data: dict, notion_data: dict) -> list[TimelineItem]:
        resume_lines = resume_data.get("bullets", [])
        items = [
            TimelineItem(
                title="GitHub Momentum",
                period="Recent",
                detail=f"Active across repositories centered on {', '.join(github_data.get('languages', [])[:3]) or 'modern engineering tools'}.",
            )
        ]
        for line in resume_lines[:2]:
            items.append(
                TimelineItem(
                    title="Experience Highlight",
                    period="Resume",
                    detail=line,
                )
            )
        if notion_data.get("content"):
            items.append(
                TimelineItem(
                    title="Thought Leadership",
                    period="Notion",
                    detail=notion_data["content"][:140],
                )
            )
        if len(items) < 3:
            items.append(
                TimelineItem(
                    title="Career Direction",
                    period="Now",
                    detail="Actively building a stronger public identity around execution, systems thinking, and product impact.",
                )
            )
        return items[:4]

    def _resume_enhancement(self, bullets: list[str], primary_focus: str) -> ResumeEnhancement:
        originals = bullets[:3] or [
            "Built software projects across academic and personal work.",
            "Worked with modern developer tools and frameworks.",
        ]
        enhanced = [
            f"Delivered {primary_focus.lower()}-oriented solutions with clearer technical ownership, stronger execution signals, and more visible business impact."
            for _ in originals
        ]
        return ResumeEnhancement(original=originals, enhanced=enhanced)

    def _github_insights(
        self, projects: list[ProjectCard], languages: list[str], primary_focus: str
    ) -> GithubInsights:
        top_repositories = projects[:3]
        hidden_gem_project = projects[-1] if projects else None
        hidden_gem = (
            f"{hidden_gem_project.name} is a hidden gem because it shows focused execution and practical systems thinking beyond headline metrics."
            if hidden_gem_project
            else "Smaller projects reveal experimentation depth and technical curiosity."
        )
        return GithubInsights(
            top_repositories=top_repositories,
            languages=languages[:10],
            contribution_highlight=f"Strong signal around {primary_focus.lower()} execution with a practical, product-oriented engineering style.",
            impact_summary=f"GitHub activity suggests a clear tilt toward {primary_focus.lower()} systems, APIs, and shipping meaningful product workflows.",
            hidden_gem=hidden_gem,
        )

    def _scores(
        self, github_data: dict, resume_data: dict, notion_data: dict, projects: list[ProjectCard]
    ) -> ScoreCard:
        completeness = 45
        completeness += 25 if github_data.get("repos") else 0
        completeness += 20 if resume_data.get("text") else 0
        completeness += 10 if notion_data.get("content") else 0
        clarity = min(96, 62 + len(projects) * 4 + (8 if resume_data.get("text") else 0))
        impact = min(95, 58 + sum(project.score for project in projects[:3]) // 8)
        return ScoreCard(
            clarity=clarity,
            impact=impact,
            completeness=min(100, completeness),
        )

    def _pitch(self, name: str, headline: str, primary_focus: str) -> str:
        return (
            f"{name} is a {headline.lower()} who stands out for translating technical complexity into clean, credible product outcomes. "
            f"Their strongest signal is {primary_focus.lower()} execution, supported by visible project work, practical architecture decisions, and a portfolio that communicates value quickly."
        )

    def _mode_views(self, story: str, projects: list[ProjectCard]) -> dict[str, ModeView]:
        project_names = ", ".join(project.name for project in projects[:3]) or "top work"
        return {
            "developer": ModeView(
                title="Developer Mode",
                summary=f"Full technical story with project depth, stack detail, and visible craft across {project_names}.",
                visible_sections=["hero", "story", "github", "projects", "skills", "resume", "timeline"],
            ),
            "recruiter": ModeView(
                title="Recruiter Mode",
                summary="Condensed view focused on impact, strongest projects, experience signals, and hiring relevance.",
                visible_sections=["hero", "story", "projects", "skills", "timeline"],
            ),
            "minimal": ModeView(
                title="Minimal Mode",
                summary=story[:180] + "...",
                visible_sections=["hero", "story", "projects"],
            ),
        }
