"""Pydantic schemas that enforce the LLM output shape."""
from pydantic import BaseModel, Field
from typing import List


class JobAnalysis(BaseModel):
    """Structured hiring insights extracted from a JD (+ optional resume)."""

    job_title: str = Field(...,
                           description="Clean job title, e.g. 'Senior Backend Engineer'")
    experience_level: str = Field(
        ...,
        description="One of: Intern, Junior, Mid, Senior, Lead, Principal",
    )
    must_have_skills: List[str] = Field(
        default_factory=list, description="Required skills explicitly stated in the JD"
    )
    nice_to_have_skills: List[str] = Field(
        default_factory=list, description="Preferred / bonus skills"
    )
    match_score: int = Field(
        0, ge=0, le=100, description="0-100 fit score (0 when no resume provided)"
    )
    missing_skills: List[str] = Field(
        default_factory=list, description="JD skills absent from the resume"
    )
    resume_tips: List[str] = Field(
        default_factory=list, description="3-5 tailored, actionable resume suggestions"
    )
