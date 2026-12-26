from pathlib import Path
import pandas as pd
from analyzer import extract_skills, calculate_match

def load_jobs(csv_path="dataset/jobs.csv") -> pd.DataFrame:
    path = Path(csv_path)
    if not path.exists():
        raise FileNotFoundError(f"Job dataset not found: {path}")
    return pd.read_csv(path).fillna("")

def recommend_jobs(resume_text: str, jobs: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    resume_skills = extract_skills(resume_text)
    rows = []
    for _, job in jobs.iterrows():
        required = {s.strip().lower() for s in str(job["skills"]).split("|") if s.strip()}
        matched = sorted(resume_skills & required)
        missing = sorted(required - resume_skills)
        rows.append({
            "role": job["role"],
            "location": job.get("location", "Not specified"),
            "level": job.get("level", "Not specified"),
            "skills": str(job["skills"]).replace("|", ", "),
            "match_score": calculate_match(resume_skills, required),
            "matched_skills": matched,
            "missing_skills": missing
        })
    return pd.DataFrame(rows).sort_values("match_score", ascending=False).head(top_n).reset_index(drop=True)
