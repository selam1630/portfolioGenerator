"use client";

import { useEffect, useRef, useState } from "react";

import type { Mode, PersonaResponse, Role } from "@/lib/types";

const API_URL =
  process.env.NEXT_PUBLIC_API_URL || "https://portfoliogenerator-6gp8.onrender.com";

const roles: Role[] = [
  "Student",
  "Software Engineer",
  "Designer",
  "Freelancer",
  "Data Scientist",
];

const loadingSteps = [
  "Analyzing GitHub commits...",
  "Extracting resume experience...",
  "Building identity graph...",
  "Generating narrative portfolio...",
];

export function PersonaApp() {
  const [githubUrl, setGithubUrl] = useState("");
  const [notionUrl, setNotionUrl] = useState("");
  const [resumeLink, setResumeLink] = useState("");
  const [role, setRole] = useState<Role>("Software Engineer");
  const [resumeFile, setResumeFile] = useState<File | null>(null);
  const [persona, setPersona] = useState<PersonaResponse | null>(null);
  const [isGenerating, setIsGenerating] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [error, setError] = useState("");
  const [activeMode, setActiveMode] = useState<Mode>("developer");
  const dashboardRef = useRef<HTMLElement | null>(null);

  useEffect(() => {
    if (!isGenerating) {
      return;
    }

    const intervalId = window.setInterval(() => {
      setStepIndex((current) => (current + 1) % loadingSteps.length);
    }, 1000);

    return () => window.clearInterval(intervalId);
  }, [isGenerating]);

  async function handleGenerate() {
    setError("");
    setIsGenerating(true);
    setStepIndex(0);

    try {
      const formData = new FormData();
      formData.append("github_url", githubUrl);
      formData.append("notion_url", notionUrl);
      formData.append("resume_link", resumeLink);
      formData.append("role", role);
      if (resumeFile) {
        formData.append("resume_file", resumeFile);
      }

      const response = await fetch(`${API_URL}/api/persona/generate`, {
        method: "POST",
        body: formData,
      });

      if (!response.ok) {
        throw new Error("Failed to generate persona");
      }

      const data = (await response.json()) as PersonaResponse;
      setPersona(data);
      setActiveMode(data.current_mode);
    } catch (requestError) {
      setError("Persona generation failed. Check that the FastAPI backend is running.");
    } finally {
      setIsGenerating(false);
    }
  }

  async function handleModeChange(mode: Mode) {
    if (!persona) {
      return;
    }

    setActiveMode(mode);
    const response = await fetch(`${API_URL}/api/persona/mode`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ persona, mode }),
    });
    const data = (await response.json()) as PersonaResponse;
    setPersona(data);
  }

  async function handleRegenerateStory() {
    if (!persona) {
      return;
    }

    const response = await fetch(`${API_URL}/api/persona/story`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ persona }),
    });
    const data = (await response.json()) as { story: string };
    setPersona({ ...persona, story: data.story });
  }

  const currentView = persona?.mode_views[activeMode];

  return (
    <main className="page-shell">
      <div className="ambient ambient-one" />
      <div className="ambient ambient-two" />

      <section className="hero-section">
        <nav className="topbar">
          <div className="brand-mark">
            <span className="brand-dot" />
            PersonaAI
          </div>
        </nav>

        <div className="hero-content">
          <div className="hero-copy">
            <span className="eyebrow">AI Personal Brand Engine</span>
            <h1>Turn your GitHub, resume, and Notion into a personal brand site.</h1>
            <div className="hero-actions">
              <button
                className="primary-button"
                onClick={() => dashboardRef.current?.scrollIntoView({ behavior: "smooth" })}
              >
                Build My Profile
              </button>
            </div>
          </div>

          <div className="hero-panel glass-card">
            <div className="source-stack">
              <div className="source-line">
                <span className="source-badge">01</span>
                <div>
                  <strong>GitHub</strong>
                </div>
              </div>
              <div className="source-line">
                <span className="source-badge">02</span>
                <div>
                  <strong>Resume</strong>
                </div>
              </div>
              <div className="source-line">
                <span className="source-badge">03</span>
                <div>
                  <strong>Notion</strong>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      <section className="workspace-section" ref={dashboardRef}>
        <div className="workspace-layout">
          <div className="dashboard-card glass-card">
            <div className="panel-header">
              <div>
                <span className="section-kicker">Input</span>
                <h2>Generate Profile</h2>
              </div>
            </div>

            <div className="field-row">
              <label className="field-group">
                <span>GitHub Link</span>
                <input
                  value={githubUrl}
                  onChange={(event) => setGithubUrl(event.target.value)}
                  placeholder="https://github.com/your-profile"
                />
              </label>

              <label className="field-group">
                <span>Role</span>
                <select value={role} onChange={(event) => setRole(event.target.value as Role)}>
                  {roles.map((roleOption) => (
                    <option key={roleOption} value={roleOption}>
                      {roleOption}
                    </option>
                  ))}
                </select>
              </label>
            </div>

            <div className="field-row">
              <label className="field-group">
                <span>Resume Upload</span>
                <label className="upload-zone">
                  <input
                    type="file"
                    accept="application/pdf"
                    onChange={(event) => setResumeFile(event.target.files?.[0] || null)}
                  />
                  <strong>{resumeFile ? resumeFile.name : "Upload resume PDF"}</strong>
                </label>
              </label>

              <label className="field-group">
                <span>Resume Link</span>
                <input
                  value={resumeLink}
                  onChange={(event) => setResumeLink(event.target.value)}
                  placeholder="https://drive.google.com/..."
                />
              </label>
            </div>

            <div className="field-row">
              <label className="field-group">
                <span>Notion page link</span>
                <input
                  value={notionUrl}
                  onChange={(event) => setNotionUrl(event.target.value)}
                  placeholder="https://www.notion.so/..."
                />
              </label>
            </div>

            <button className="primary-button full-width" onClick={handleGenerate} disabled={isGenerating}>
              {isGenerating ? "Generating..." : "Generate Personal Brand"}
            </button>

            {error ? <p className="error-text">{error}</p> : null}

            <div className="processing-card">
              <div className="progress-bar">
                <span style={{ width: `${((stepIndex + 1) / loadingSteps.length) * 100}%` }} />
              </div>
              <div className="processing-steps">
                {loadingSteps.map((step, index) => (
                  <div
                    key={step}
                    className={`processing-step ${isGenerating && index === stepIndex ? "active" : ""}`}
                  >
                    <span>{index + 1}</span>
                    <p>{step}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

            <div className="preview-column">
              <div className="preview-header">
                <div>
                  <span className="section-kicker">Preview</span>
                  <h2>Portfolio Preview</h2>
                </div>
              {persona ? (
                <div className="source-status">
                  {Object.entries(persona.source_status).map(([source, status]) => (
                    <span key={source} className={`source-pill ${status}`}>
                      {source}: {status}
                    </span>
                  ))}
                </div>
              ) : null}
            </div>

            {persona ? (
              <div className="preview-shell">
                <aside className="control-panel glass-card">
                  <span className="section-kicker">Controls</span>
                  <button className="secondary-button small" onClick={handleRegenerateStory}>
                    Regenerate
                  </button>
                  <div className="mode-switcher">
                    {(["developer", "recruiter", "minimal"] as Mode[]).map((mode) => (
                      <button
                        key={mode}
                        className={activeMode === mode ? "mode-button active" : "mode-button"}
                        onClick={() => handleModeChange(mode)}
                      >
                        {mode}
                      </button>
                    ))}
                  </div>
                  <div className="score-stack compact">
                    <div className="score-row">
                      <span>Clarity</span>
                      <strong>{persona.scores.clarity}</strong>
                    </div>
                    <div className="score-row">
                      <span>Impact</span>
                      <strong>{persona.scores.impact}</strong>
                    </div>
                    <div className="score-row">
                      <span>Completeness</span>
                      <strong>{persona.scores.completeness}</strong>
                    </div>
                  </div>
                </aside>

                <section className="portfolio-preview glass-card">
                  <div className="portfolio-hero">
                    <div className="portfolio-identity">
                      <div className="avatar-shell">
                        <img
                          src={`https://api.dicebear.com/9.x/glass/svg?seed=${persona.profile.avatar_seed}`}
                          alt={persona.profile.name}
                        />
                      </div>
                      <div>
                        <span className="location-badge">{persona.profile.location}</span>
                        <h3>{persona.profile.name}</h3>
                        <p className="headline-text">{persona.profile.headline}</p>
                      </div>
                    </div>
                    <button className="primary-button">Hire Me</button>
                  </div>

                  {currentView?.visible_sections.includes("story") ? (
                    <section className="content-section">
                      <div className="section-title-row">
                        <span className="section-kicker">About</span>
                      </div>
                      <p>{persona.story}</p>
                      <div className="pitch-card">
                        <span>Pitch</span>
                        <p>{persona.pitch}</p>
                      </div>
                    </section>
                  ) : null}

                  {currentView?.visible_sections.includes("github") ? (
                    <section className="content-section">
                      <div className="section-title-row">
                        <span className="section-kicker">GitHub</span>
                      </div>
                      <p>{persona.github_insights.impact_summary}</p>
                      <div className="tag-row">
                        {persona.github_insights.languages.map((language) => (
                          <span key={language} className="tag">
                            {language}
                          </span>
                        ))}
                      </div>
                      <div className="dna-grid">
                        {Object.entries(persona.dev_dna).map(([key, value]) => (
                          <div key={key} className="dna-card">
                            <span>{key}</span>
                            <strong>{value}%</strong>
                          </div>
                        ))}
                      </div>
                    </section>
                  ) : null}

                  {currentView?.visible_sections.includes("projects") ? (
                    <section className="content-section">
                      <div className="section-title-row">
                        <span className="section-kicker">Projects</span>
                      </div>
                      <div className="projects-grid">
                        {persona.projects.map((project) => (
                          <article key={project.name} className="project-card">
                            <div className="project-topline">
                              <h4>{project.name}</h4>
                              <span>{project.impact_label}</span>
                            </div>
                            <p>{project.description}</p>
                            <div className="tag-row">
                              {project.tech_stack.map((tech) => (
                                <span key={tech} className="tag">
                                  {tech}
                                </span>
                              ))}
                            </div>
                          </article>
                        ))}
                      </div>
                    </section>
                  ) : null}

                  {currentView?.visible_sections.includes("skills") ? (
                    <section className="content-section">
                      <div className="section-title-row">
                        <span className="section-kicker">Skills</span>
                      </div>
                      <div className="skills-grid">
                        {persona.skills.map((group) => (
                          <div key={group.category} className="skill-card">
                            <h4>{group.category}</h4>
                            <div className="tag-row">
                              {group.items.map((item) => (
                                <span key={item} className="tag">
                                  {item}
                                </span>
                              ))}
                            </div>
                          </div>
                        ))}
                      </div>
                    </section>
                  ) : null}

                  {currentView?.visible_sections.includes("resume") ? (
                    <section className="content-section">
                      <div className="section-title-row">
                        <span className="section-kicker">Resume</span>
                      </div>
                      <div className="resume-compare">
                        <div className="resume-column">
                          <h4>Original</h4>
                          {persona.resume_enhancement.original.map((item, index) => (
                            <p key={`${item}-${index}`}>{item}</p>
                          ))}
                        </div>
                        <div className="resume-column">
                          <h4>AI Enhanced</h4>
                          {persona.resume_enhancement.enhanced.map((item, index) => (
                            <p key={`${item}-${index}`}>{item}</p>
                          ))}
                        </div>
                      </div>
                    </section>
                  ) : null}

                  {currentView?.visible_sections.includes("timeline") ? (
                    <section className="content-section">
                      <div className="section-title-row">
                        <span className="section-kicker">Timeline</span>
                      </div>
                      <div className="timeline">
                        {persona.timeline.map((item) => (
                          <div key={`${item.title}-${item.period}`} className="timeline-item">
                            <span>{item.period}</span>
                            <div>
                              <strong>{item.title}</strong>
                              <p>{item.detail}</p>
                            </div>
                          </div>
                        ))}
                      </div>
                    </section>
                  ) : null}
                </section>
              </div>
            ) : (
              <div className="empty-preview glass-card">
                <span className="section-kicker">Preview</span>
                <h3>Your generated portfolio will appear here.</h3>
              </div>
            )}
          </div>
        </div>
      </section>
    </main>
  );
}
