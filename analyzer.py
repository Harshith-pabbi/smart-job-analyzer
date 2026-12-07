"""LLM extraction layer: prompt, API call, JSON parsing, schema validation."""
import json
import os
import re
from typing import Optional

from groq import Groq, AuthenticationError, RateLimitError, APIError
from pydantic import ValidationError

from schemas import JobAnalysis
from keyword_matcher import extract_skills, matching_items

MODEL = "openai/gpt-oss-120b"

SYSTEM_PROMPT = """You are an expert technical recruiter and ATS analyzer.

Analyze the provided job description (and optionally a candidate resume) and
return a STRICT JSON object matching this exact schema:

{
  "job_title": "string",
  "experience_level": "string (Intern | Junior | Mid | Senior | Lead | Principal)",
  "must_have_skills": ["array of concise skill keywords"],
  "nice_to_have_skills": ["array of concise skill keywords"],
  "match_score": integer 0-100,
  "missing_skills": ["array of JD skills absent from the resume"],
  "resume_tips": ["3-5 specific, actionable bullet-point suggestions"]
}

Hard rules:
- Return ONLY valid JSON. No markdown, no code fences, no prose.
- If NO resume is provided: set match_score=0, missing_skills=[], resume_tips=[].
- If a resume IS provided: compute match_score from skill overlap + experience alignment.
- Skills must be short keywords (e.g. "Python", "React", "AWS", "PostgreSQL").
- Separate must-have (required) from nice-to-have (preferred) based on JD wording.
"""


def _extract_json(raw: str) -> dict:
    """Robustly pull JSON out of an LLM response."""
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", raw, re.DOTALL)
        if match:
            return json.loads(match.group())
        raise ValueError(f"LLM returned non-JSON output: {raw[:200]}...")


def analyze_job(job_description: str, resume_text: Optional[str] = None) -> JobAnalysis:
    """Run the LLM and return a validated JobAnalysis object."""
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        skills = extract_skills(job_description)
        if resume_text and resume_text.strip():
            matched, missing = matching_items(resume_text, job_description)
            tips = [
                "Use verified terms from the job description naturally in your Skills and Experience sections.",
                "Add quantified achievements that demonstrate the missing required capabilities.",
            ]
        else:
            matched, missing = [], []
            tips = []
        return JobAnalysis(
            job_title="Extracted Job Role",
            experience_level="Not specified",
            must_have_skills=skills[:12],
            nice_to_have_skills=[],
            match_score=round(len(matched) * 100 / len(skills)) if skills else 0,
            missing_skills=missing,
            resume_tips=tips,
        )

    client = Groq(api_key=api_key)

    user_content = f"JOB DESCRIPTION:\n{job_description.strip()}"
    if resume_text and resume_text.strip():
        user_content += f"\n\nCANDIDATE RESUME:\n{resume_text.strip()}"
    else:
        user_content += (
            "\n\n(No resume provided — set match_score=0, missing_skills=[], "
            "resume_tips=[]. Focus only on JD extraction.)"
        )

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_content},
            ],
            response_format={"type": "json_object"},
            temperature=0.2,
            max_tokens=1500,
        )
    except AuthenticationError:
        raise ValueError("Invalid GROQ_API_KEY. Check your .env / secrets.")
    except RateLimitError:
        raise ValueError("Groq rate limit hit. Wait a moment and retry.")
    except APIError as e:
        raise RuntimeError(f"Groq API error: {e}")

    raw = response.choices[0].message.content or ""
    data = _extract_json(raw)

    try:
        return JobAnalysis(**data)
    except ValidationError as e:
        raise ValueError(f"LLM output failed schema validation:\n{e}")
