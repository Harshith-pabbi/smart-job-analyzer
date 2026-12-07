"""Transparent, rule-based ATS compatibility scoring."""
import re
from typing import Dict, List

from keyword_matcher import extract_keywords, extract_skills, matching_items


def _percentage(numerator: int, denominator: int) -> int:
    if denominator <= 0:
        return 0
    return max(0, min(100, round(numerator * 100 / denominator)))


def _extract_required_years(job_description: str) -> int:
    matches = re.findall(
        r"(\d+)\s*(?:\+?\s*(?:years?|yrs))",
        (job_description or "").lower(),
    )
    return max([int(value) for value in matches], default=0)


def _extract_resume_years(resume_text: str) -> int:
    matches = re.findall(
        r"(\d+)\s*(?:\+?\s*(?:years?|yrs))",
        (resume_text or "").lower(),
    )
    return max([int(value) for value in matches], default=0)


def calculate_ats_score(resume_text: str, job_description: str = "") -> Dict:
    """Calculate an estimated compatibility score using a documented weighted model."""
    resume = (resume_text or "").strip()
    jd = (job_description or "").strip()

    if not resume:
        return {
            "overall_score": 0,
            "breakdown": {
                "resume_parsing_quality": 0,
                "keyword_relevance": 0,
                "skills_relevance": 0,
                "resume_structure": 0,
                "experience_relevance": 0,
            },
            "matching_skills": [],
            "missing_skills": [],
            "matching_keywords": [],
            "missing_keywords": [],
            "formatting_issues": ["No resume text was provided."],
            "suggestions": ["Upload a text-based PDF or DOCX resume."],
        }

    words = re.findall(r"\b[\w+#.-]+\b", resume)
    char_count = len(resume)
    parsing_quality = 15 if char_count >= 500 and len(words) >= 80 else (
        12 if char_count >= 250 and len(words) >= 40 else (
            8 if char_count >= 100 and len(words) >= 20 else 4
        )
    )

    resume_skills = set(extract_skills(resume))
    jd_skills = extract_skills(jd) if jd else []
    if jd:
        matching_skills = [skill for skill in jd_skills if skill in resume_skills]
        missing_skills = [skill for skill in jd_skills if skill not in resume_skills]
        skill_relevance = _percentage(len(matching_skills), len(jd_skills))
        jd_keywords = extract_keywords(jd, 30)
        resume_lower = resume.lower()
        matching_keywords = [
            keyword for keyword in jd_keywords
            if re.search(r"(?<![a-z0-9])" + re.escape(keyword).replace(r"\ ", r"[\s\-_/]+") + r"(?![a-z0-9])", resume_lower)
        ]
        missing_keywords = [keyword for keyword in jd_keywords if keyword not in matching_keywords]
        keyword_relevance = _percentage(len(matching_keywords), len(jd_keywords))
    else:
        matching_skills = sorted(resume_skills)
        missing_skills = []
        matching_keywords = []
        missing_keywords = []
        skill_relevance = 100 if len(resume_skills) >= 5 else min(100, len(resume_skills) * 12)
        keyword_relevance = 100 if char_count >= 500 else min(100, char_count // 5)

    lower_resume = resume.lower()
    sections = ("summary", "experience", "work history", "skills", "education", "projects")
    section_count = sum(1 for section in sections if re.search(rf"(?m)^\s*{re.escape(section)}(?:\s|:|-|$)", lower_resume))
    contact_score = 4 if re.search(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", lower_resume) else 0
    contact_score += 3 if re.search(r"(?:\+?\d[\d ().-]{7,}\d)", resume) else 0
    structure_points = min(15, section_count * 2 + contact_score)

    required_years = _extract_required_years(jd)
    resume_years = _extract_resume_years(resume)
    if jd and required_years:
        experience_relevance = _percentage(resume_years, required_years)
    elif re.search(r"\b(experience|employment|worked|developed|led|managed)\b", lower_resume):
        experience_relevance = 100 if resume_years else 70
    else:
        experience_relevance = 40

    breakdown = {
        "resume_parsing_quality": _percentage(parsing_quality, 15),
        "keyword_relevance": keyword_relevance,
        "skills_relevance": skill_relevance,
        "resume_structure": _percentage(structure_points, 15),
        "experience_relevance": experience_relevance,
    }
    overall = round(
        breakdown["resume_parsing_quality"] * 0.15
        + breakdown["keyword_relevance"] * 0.30
        + breakdown["skills_relevance"] * 0.25
        + breakdown["resume_structure"] * 0.15
        + breakdown["experience_relevance"] * 0.15
    )

    formatting_issues: List[str] = []
    if section_count < 4:
        formatting_issues.append("Add clear sections such as Summary, Skills, Experience, Education, and Projects.")
    if not re.search(r"[\w.+-]+@[\w.-]+\.[a-z]{2,}", lower_resume):
        formatting_issues.append("Add a professional email address.")
    if len(words) < 200:
        formatting_issues.append("Resume appears unusually short; include measurable achievements and relevant details.")
    if "\n" not in resume and len(resume) > 300:
        formatting_issues.append("Use line breaks and bullet points to improve ATS readability.")

    suggestions: List[str] = []
    if missing_skills:
        suggestions.append("Add the relevant missing skills only if you genuinely have that experience: " + ", ".join(missing_skills[:8]) + ".")
    if missing_keywords:
        suggestions.append("Mirror high-priority job-description terms naturally in the relevant resume sections.")
    if formatting_issues:
        suggestions.append("Improve resume structure and ensure all core sections use standard headings.")
    if experience_relevance < 100:
        suggestions.append("Quantify responsibilities and achievements with metrics, scope, and years of relevant experience.")
    if not suggestions:
        suggestions.append("Tailor the resume summary and add 2–3 quantified achievements most relevant to the role.")

    return {
        "overall_score": min(100, max(0, overall)),
        "breakdown": breakdown,
        "matching_skills": matching_skills,
        "missing_skills": missing_skills,
        "matching_keywords": matching_keywords,
        "missing_keywords": missing_keywords,
        "formatting_issues": formatting_issues,
        "suggestions": suggestions,
    }