import re

# Extend this list to recognize more skills for your academic dataset.
SKILL_KEYWORDS = {
    "python", "java", "c++", "sql", "html", "css", "javascript",
    "react", "node.js", "machine learning", "deep learning", "nlp",
    "data analysis", "pandas", "numpy", "scikit-learn", "tensorflow",
    "pytorch", "excel", "power bi", "tableau", "aws", "azure",
    "git", "github", "communication", "problem solving", "statistics",
    "flask", "django", "streamlit", "mongodb", "mysql", "postgresql",
    "rest api", "linux", "docker"
}

def normalize_text(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower())

def extract_skills(text: str) -> set:
    """Return known skills found in resume text."""
    normalized = normalize_text(text)
    found = set()
    for skill in SKILL_KEYWORDS:
        pattern = r"(?<![a-z0-9])" + re.escape(skill) + r"(?![a-z0-9])"
        if re.search(pattern, normalized):
            found.add(skill)
    return found

def estimate_experience(text: str) -> str:
    """Look for simple patterns such as '2 years experience'; this is approximate."""
    normalized = normalize_text(text)
    patterns = [
        r"(\d{1,2})\+?\s*(?:years|yrs)\s+(?:of\s+)?experience",
        r"experience\s*(?:of\s*)?(\d{1,2})\+?\s*(?:years|yrs)"
    ]
    for pattern in patterns:
        match = re.search(pattern, normalized)
        if match:
            return f"{match.group(1)} year(s) (estimated)"
    if "fresher" in normalized or "entry-level" in normalized:
        return "Fresher / entry-level (mentioned)"
    return "Not identified"

def calculate_match(resume_skills: set, required_skills: set) -> int:
    if not required_skills:
        return 0
    return round(len(resume_skills & required_skills) / len(required_skills) * 100)
