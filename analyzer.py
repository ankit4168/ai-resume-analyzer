import re
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

SKILLS = [
    "python", "java", "c++", "javascript", "sql", "html", "css", "react",
    "django", "flask", "fastapi", "pandas", "numpy", "scikit-learn",
    "tensorflow", "pytorch", "machine learning", "deep learning", "nlp",
    "data analysis", "git", "github", "docker", "aws", "excel", "power bi",
    "tableau", "mongodb", "mysql", "rest api", "communication", "teamwork",
]

SECTIONS = ["education", "experience", "projects", "skills", "certification"]


def extract_text(file):
    """PDF ya TXT file se text nikalta hai."""
    name = getattr(file, "name", str(file)).lower()
    if name.endswith(".pdf"):
        reader = PdfReader(file)
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if hasattr(file, "read"):
        data = file.read()
        return data.decode("utf-8", errors="ignore") if isinstance(data, bytes) else data
    with open(file, encoding="utf-8", errors="ignore") as f:
        return f.read()


def find_skills(text):
    text = text.lower()
    return [s for s in SKILLS if re.search(r"(?<![a-z+])" + re.escape(s) + r"(?![a-z+])", text)]


def match_score(resume, job_desc):
    """TF-IDF + cosine similarity se resume aur JD ka match % nikalta hai."""
    vec = TfidfVectorizer(stop_words="english")
    matrix = vec.fit_transform([resume, job_desc])
    return round(float(cosine_similarity(matrix[0], matrix[1])[0][0]) * 100, 2)


def analyze(resume_text, job_desc=""):
    result = {
        "skills_found": find_skills(resume_text),
        "sections_found": [s for s in SECTIONS if s in resume_text.lower()],
        "has_email": bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", resume_text)),
        "has_phone": bool(re.search(r"\+?\d[\d\s-]{8,}\d", resume_text)),
        "word_count": len(resume_text.split()),
    }
    result["sections_missing"] = [s for s in SECTIONS if s not in result["sections_found"]]

    suggestions = []
    if not result["has_email"]:
        suggestions.append("Email address add karein.")
    if not result["has_phone"]:
        suggestions.append("Phone number add karein.")
    for s in result["sections_missing"]:
        suggestions.append(f"'{s.title()}' section add karein.")
    if result["word_count"] < 150:
        suggestions.append("Resume bahut chhota hai, details badhayein.")
    if result["word_count"] > 900:
        suggestions.append("Resume bahut lamba hai, 1-2 page rakhein.")

    if job_desc.strip():
        result["match_score"] = match_score(resume_text, job_desc)
        jd_skills = find_skills(job_desc)
        result["missing_skills"] = [s for s in jd_skills if s not in result["skills_found"]]
        if result["missing_skills"]:
            suggestions.append("Job ke hisaab se ye skills add karein: " + ", ".join(result["missing_skills"]))

    base = 100 - 10 * len(result["sections_missing"]) - (10 if not result["has_email"] else 0) - (10 if not result["has_phone"] else 0)
    result["resume_score"] = max(base, 0)
    result["suggestions"] = suggestions
    return result
