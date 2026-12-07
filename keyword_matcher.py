import re
from typing import Iterable, List, Set


STOP_WORDS = {
    "about", "above", "after", "again", "against", "also", "among", "and", "are",
    "because", "been", "before", "being", "below", "between", "both", "but", "can",
    "candidate", "company", "could", "description", "does", "doing", "during",
    "each", "experience", "from", "have", "into", "its", "job", "join", "must",
    "our", "preferred", "responsibilities", "required", "role", "should", "such",
    "that", "their", "them", "then", "there", "these", "they", "this", "those",
    "through", "under", "using", "want", "well", "will", "with", "work", "years",
}

SKILL_LEXICON = {
    "python", "java", "javascript", "typescript", "c#", "c++", "go", "rust",
    "react", "angular", "vue", "node.js", "next.js", "express",
    "fastapi", "django", "flask", "spring", "spring boot",
    "sql", "mysql", "postgresql", "postgres", "mongodb", "redis", "oracle",
    "aws", "azure", "gcp", "google cloud", "docker", "kubernetes", "terraform",
    "git", "github", "gitlab", "jenkins", "ci/cd", "github actions",
    "linux", "rest", "rest api", "graphql", "microservices", "kafka", "rabbitmq",
    "machine learning", "deep learning", "tensorflow", "pytorch", "scikit-learn",
    "pandas", "numpy", "nlp", "tableau", "power bi", "excel", "agile", "scrum",
    "html", "css", "sass", "bootstrap", "tailwind", "testing", "selenium",
    "unit testing", "pytest", "jira", "communication", "leadership",
}


def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", (text or "").lower()).strip()


def _contains_phrase(text: str, phrase: str) -> bool:
    pattern = r"(?<![a-z0-9])" + re.escape(phrase).replace(r"\ ", r"[\s\-_/]+") + r"(?![a-z0-9])"
    return re.search(pattern, text, re.IGNORECASE) is not None


def extract_skills(text: str) -> List[str]:
    """Extract known technical and professional skills from text."""
    normalized = normalize_text(text)
    found = [skill for skill in SKILL_LEXICON if _contains_phrase(normalized, skill)]
    return sorted(set(found), key=str.lower)


def extract_keywords(text: str, limit: int = 30) -> List[str]:
    """Extract useful multi-word or longer terms from text."""
    normalized = normalize_text(text)
    skills = extract_skills(normalized)
    words = re.findall(r"[a-z][a-z0-9+#./-]{2,}", normalized)
    counts = {}
    for word in words:
        if word not in STOP_WORDS and not word.isdigit():
            counts[word] = counts.get(word, 0) + 1

    candidates = {skill: 5 for skill in skills}
    candidates.update({word: count for word, count in counts.items() if count >= 1})
    ranked = sorted(candidates, key=lambda item: (-candidates[item], item.lower()))
    return ranked[:limit]


def matching_items(resume_text: str, jd_text: str) -> tuple[List[str], List[str]]:
    """Return matching and missing JD skills or keywords."""
    resume = normalize_text(resume_text)
    jd_skills = extract_skills(jd_text)
    matching = [skill for skill in jd_skills if _contains_phrase(resume, skill)]
    missing = [skill for skill in jd_skills if not _contains_phrase(resume, skill)]
    return matching, missing


def keyword_overlap(resume_text: str, jd_text: str, limit: int = 30) -> tuple[List[str], List[str]]:
    jd_keywords = set(extract_keywords(jd_text, limit))
    resume = normalize_text(resume_text)
    matching = []
    for keyword in extract_keywords(jd_text, limit):
        if _contains_phrase(resume, keyword):
            matching.append(keyword)
    missing = [keyword for keyword in jd_keywords if keyword not in matching]
    return matching, missing