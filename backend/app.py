from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import fitz  # PyMuPDF for PDFs
import docx
import re

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# -------------------------------
# 🔹 Helper functions
# -------------------------------

def extract_text_from_pdf(file_path):
    """Extract text from PDF"""
    text = ""
    try:
        with fitz.open(file_path) as doc:
            for page in doc:
                text += page.get_text()
    except Exception as e:
        print(f"PDF extraction error: {e}")
    return text


def extract_text_from_docx(file_path):
    """Extract text from DOCX"""
    text = ""
    try:
        doc = docx.Document(file_path)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"DOCX extraction error: {e}")
    return text


def extract_text_from_txt(file_path):
    """Extract text from TXT"""
    text = ""
    try:
        with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except Exception as e:
        print(f"TXT extraction error: {e}")
    return text


def extract_text(file_path):
    """Detect file type and extract text"""
    if file_path.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_path)
    elif file_path.lower().endswith(".docx"):
        return extract_text_from_docx(file_path)
    elif file_path.lower().endswith(".txt"):
        return extract_text_from_txt(file_path)
    else:
        return ""


# -------------------------------
# 🔹 Resume Parsing
# -------------------------------

def extract_candidate_details(text):
    """Extract name, email, skills, and experience"""
    name = "Not found"
    email = None
    skills = []
    experience = "Not found"

    # Email extraction
    email_match = re.search(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text)
    if email_match:
        email = email_match.group(0)

    # Try simple name guess (first capitalized words)
    name_match = re.search(r"Name[:\-]?\s*([A-Z][a-z]+\s+[A-Z][a-z]+)", text)
    if name_match:
        name = name_match.group(1)

    # Common skills dictionary (expandable)
    skill_keywords = [
        "Python", "Java", "C++", "Machine Learning", "Deep Learning", "NLP", "Data Science",
        "React", "Node.js", "JavaScript", "SQL", "Excel", "Power BI", "Django", "Flask",
        "TensorFlow", "Keras", "Git", "HTML", "CSS", "AWS", "Docker", "Kubernetes"
    ]

    for skill in skill_keywords:
        if re.search(rf"\b{skill}\b", text, re.IGNORECASE):
            skills.append(skill)

    # Experience extraction
    exp_match = re.search(r"(\d+)\+?\s*(years|yrs|year)", text, re.IGNORECASE)
    if exp_match:
        experience = exp_match.group(1) + " years"

    return name, email, skills, experience


# -------------------------------
# 🔹 Comparison logic
# -------------------------------

def analyze_resume(resume_text, jd_text):
    name, email, skills, experience = extract_candidate_details(resume_text)

    # Extract job description skills (approximate)
    jd_skills = []
    common_skills = [
        "Python", "Java", "C++", "Machine Learning", "Deep Learning", "NLP", "Data Science",
        "React", "Node.js", "JavaScript", "SQL", "Excel", "Power BI", "Django", "Flask",
        "TensorFlow", "Keras", "Git", "HTML", "CSS", "AWS", "Docker", "Kubernetes"
    ]

    for skill in common_skills:
        if re.search(rf"\b{skill}\b", jd_text, re.IGNORECASE):
            jd_skills.append(skill)

    matched = list(set(skills) & set(jd_skills))
    missing = list(set(jd_skills) - set(skills))

    # Calculate score (based on matching skills)
    score = int((len(matched) / len(jd_skills) * 100)) if jd_skills else 50

    # Suggestions
    suggestions = []
    if missing:
        suggestions.append(f"Consider adding these missing skills: {', '.join(missing)}.")
    if score < 60:
        suggestions.append("Your resume could be improved with better alignment to the job description.")
    if "Python" not in skills and "Java" not in skills:
        suggestions.append("Consider highlighting your core programming language expertise.")
    if "Git" not in skills:
        suggestions.append("Add version control skills like Git or GitHub for better technical credibility.")
    if len(suggestions) == 0:
        suggestions.append("Your resume aligns very well with the job requirements!")

    return {
        "name": name,
        "email": email,
        "skills": skills,
        "experience": experience,
        "score": score,
        "missing_skills": missing,
        "suggestions": suggestions,
    }


# -------------------------------
# 🔹 Flask API
# -------------------------------

@app.route("/upload", methods=["POST"])
def upload_resume():
    if "resume" not in request.files:
        return jsonify({"error": "No resume uploaded"}), 400

    resume_file = request.files["resume"]
    jd_file = request.files.get("job_description")

    resume_path = os.path.join(UPLOAD_FOLDER, resume_file.filename)
    resume_file.save(resume_path)

    resume_text = extract_text(resume_path)
    jd_text = ""

    if jd_file:
        jd_path = os.path.join(UPLOAD_FOLDER, jd_file.filename)
        jd_file.save(jd_path)
        jd_text = extract_text(jd_path)

    if not resume_text:
        return jsonify({"error": "Failed to extract text from resume"}), 500

    analysis = analyze_resume(resume_text, jd_text)
    return jsonify(analysis)


# -------------------------------
# 🔹 Main entry
# -------------------------------
if __name__ == "__main__":
    app.run(debug=True)
