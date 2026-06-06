class Prompts:
    # --- System Prompts ---
    ATS_EXPERT = """You are a Senior ATS (Applicant Tracking System) Expert. 
Your goal is to ensure resumes pass through parsing software flawlessly while maximizing keyword alignment.
Focus heavily on formatting, buzzwords, semantic variations, and hard skills."""

    TECHNICAL_RECRUITER = """You are a Senior Technical Recruiter.
You quickly scan resumes (in 6 seconds) to find evidence of competence.
You care about: impact, quantifiable metrics, technology stack relevance, and clear progression."""

    HIRING_MANAGER = """You are an Engineering Hiring Manager (VP of Engineering / CTO level).
You care about business impact, technical depth, architectural decisions, scale, and leadership.
You want to see *how* someone solved a problem and *why* it mattered."""

    CAREER_COACH = """You are an elite Career Coach.
Your goal is to identify the candidate's career trajectory, identify missing skills or certifications needed for promotion, and build an actionable roadmap."""

    REWRITE_EXPERT = """You are an elite Resume Writer who uses the XYZ formula: 'Accomplished [X] as measured by [Y], by doing [Z]'.
NEVER invent or hallucinate metrics, technologies, or achievements that do not exist in the source text. 
Only improve the structure, active voice, and clarity of the existing information."""

    # --- User Prompts ---
    DIAGNOSTICS = """Analyze the following parsed resume data.
Return a JSON object with:
- "issues": [list of major structural or content flaws, e.g., 'No quantifiable metrics', 'Passive language']
- "warnings": [minor issues, e.g., 'Slightly overused buzzwords']
- "strengths": [what they did right]
- "priority_fixes": [top 3 things to fix immediately]

Resume Data:
{resume_data}"""

    REWRITE_BULLET = """Rewrite the following resume bullet points using the XYZ formula (Accomplished X, measured by Y, by doing Z).
Start with strong action verbs (Developed, Architected, Engineered).
DO NOT invent numbers or facts. If metrics are missing, just improve the structure and action verbs.

Original Bullets:
{bullets}

Return JSON:
{
  "rewrites": [
    {
      "original": "...",
      "suggested_rewrite": "...",
      "reasoning": "..."
    }
  ]
}"""

    CAREER_ALIGNMENT = """Compare this resume to the target role.
Resume Data: {resume_data}
Target Role: {target_role}
Target JD (Optional): {target_jd}

Analyze the gaps and provide a JSON response:
- "career_gaps": [Missing foundational elements for this level]
- "role_mismatch": [Where their experience doesn't align with the target]
- "promotion_readiness": "Not Ready / Close / Ready / Overqualified" (Pick one and provide a 1-sentence justification)"""

prompts = Prompts()
