export type Role =
  | "Student"
  | "Software Engineer"
  | "Designer"
  | "Freelancer"
  | "Data Scientist";

export type Mode = "developer" | "recruiter" | "minimal";

export type ProjectCard = {
  name: string;
  description: string;
  tech_stack: string[];
  impact_label: string;
  score: number;
  url: string;
};

export type SkillGroup = {
  category: string;
  items: string[];
};

export type TimelineItem = {
  title: string;
  period: string;
  detail: string;
};

export type PersonaResponse = {
  profile: {
    name: string;
    headline: string;
    location: string;
    role: Role;
    avatar_seed: string;
    open_to_work: boolean;
  };
  story: string;
  github_insights: {
    top_repositories: ProjectCard[];
    languages: string[];
    contribution_highlight: string;
    impact_summary: string;
    hidden_gem: string;
  };
  projects: ProjectCard[];
  skills: SkillGroup[];
  resume_enhancement: {
    original: string[];
    enhanced: string[];
  };
  timeline: TimelineItem[];
  scores: {
    clarity: number;
    impact: number;
    completeness: number;
  };
  dev_dna: Record<string, number>;
  mode_views: Record<
    Mode,
    {
      title: string;
      summary: string;
      visible_sections: string[];
    }
  >;
  current_mode: Mode;
  pitch: string;
  source_status: Record<string, string>;
};

