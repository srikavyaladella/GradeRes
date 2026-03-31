# utils/resume_parser.py
import spacy
import re
from datetime import datetime
import dateutil.parser as dparser  

# Load spaCy model (ensure en_core_web_sm is installed)
nlp = spacy.load("en_core_web_sm")

def extract_email(text):
    pattern = r'[\w\.-]+@[\w\.-]+'
    matches = re.findall(pattern, text)
    return matches[0] if matches else None

def extract_phone(text):
    # Basic 10-digit phone match; you can expand for international formats
    pattern = r'\b\d{10}\b'
    matches = re.findall(pattern, text)
    return matches[0] if matches else None

def extract_skills(text):
    skills_list = [
        'python', 'java', 'c++', 'javascript', 'html', 'css', 'flask',
        'django', 'react', 'node', 'machine learning', 'deep learning',
        'data science', 'nlp', 'pandas', 'numpy', 'sql', 'excel'
    ]
    text_lower = text.lower()
    found_skills = [skill for skill in skills_list if skill in text_lower]
    return list(set(found_skills))

def extract_name(text, doc=None):
    """
    Try to extract the candidate's name.
    Strategy:
      1. Use spaCy PERSON entities (first PERSON entity that's likely a name).
      2. Fallback: look at the first few non-empty lines — if there's a short (<=4 words)
         line with capitalized words, assume it's the name.
    Returns a string name or None.
    """
    if not doc:
        doc = nlp(text)

    # 1) spaCy PERSON entities
    persons = [ent.text.strip() for ent in doc.ents if ent.label_ == "PERSON"]
    if persons:
        # Return the first reasonable PERSON entity
        for p in persons:
            # filter out short tokens that are unlikely names like single initials or numbers
            if len(p.split()) <= 5 and re.search(r'[A-Za-z]', p):
                return p

    # 2) Heuristic: first non-empty line(s)
    # Clean text and split into lines
    lines = [line.strip() for line in text.splitlines() if line.strip()]
    # Consider first 5 lines for a name candidate
    for i in range(min(5, len(lines))):
        line = lines[i]
        # Remove common headings like "Resume", "Curriculum Vitae", etc.
        if re.search(r'^(resume|curriculum vitae|cv|profile|summary)$', line, re.I):
            continue
        # If the line has between 1 and 4 words and they start with uppercase,
        # treat it as a likely name. Also exclude lines that contain '@' or digits
        words = line.split()
        if 1 <= len(words) <= 4 and not re.search(r'[@\d]', line):
            cap_words = sum(1 for w in words if re.match(r'^[A-Z][a-zA-Z\-\.]*$', w))
            if cap_words >= 1 and cap_words / len(words) >= 0.5:
                # Return the cleaned line as a name candidate
                return line

    return None

def extract_experience(text):
    """
    Extracts total years of experience from text.
    Looks for both explicit mentions (e.g., '5 years') and date ranges ('Jan 2018 - Jun 2021').
    Returns a readable string (e.g., '3.5 years') or None.
    """
    # First, try explicit 'X years' style patterns
    explicit_patterns = [
        r'(\d{1,2}\s*-\s*\d{1,2})\s*(?:years|yrs|year)',
        r'(\d{1,2}\+)\s*(?:years|yrs|year)',
        r'(\d{1,2})\s*(?:\+)?\s*(?:years|yrs|year)',
        r'total experience of\s*(\d{1,2})\s*(?:years|yrs|year)',
        r'experience[:\s]*\b(\d{1,2})\b\s*(?:years|yrs|year)',
        r'\b(\d{1,2})\s+years of experience\b',
    ]
    for pat in explicit_patterns:
        m = re.search(pat, text, flags=re.I)
        if m:
            val = m.group(1).strip()
            val = re.sub(r'\s*-\s*', '-', val)
            val = re.sub(r'\s+\+\s*', '+', val)
            if re.match(r'^\d{1,2}$', val):
                return f"{val} years"
            return f"{val} years"

    # --- If no explicit value found, check for date ranges like "Jan 2018 - Jun 2021"
    pattern = r'([A-Za-z]{3,9}\.?\s*\d{4})\s*[-–]\s*(Present|\d{4})'
    matches = re.findall(pattern, text, flags=re.I)
    total_months = 0

    for start, end in matches:
        try:
            start_date = dparser.parse(start, fuzzy=True, default=datetime(1900, 1, 1))
            if re.search(r'present', end, re.I):
                end_date = datetime.now()
            else:
                end_date = dparser.parse(end, fuzzy=True, default=datetime(1900, 1, 1))

            # Compute duration
            months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
            if months > 0:
                total_months += months
        except Exception:
            continue

    if total_months > 0:
        total_years = round(total_months / 12, 1)
        return f"{total_years} years (calculated from date ranges)"

    return None

def analyze_resume(text):
    """
    Perform basic NLP analysis on resume text and include:
       - name
       - experience
       - email
       - phone
       - skills
       - entities
       - token and sentence counts
    """
    doc = nlp(text)

    # Named Entities
    entities = [(ent.text, ent.label_) for ent in doc.ents]

    # Extract basic info
    email = extract_email(text)
    phone = extract_phone(text)
    skills = extract_skills(text)
    name = extract_name(text, doc=doc)
    experience = extract_experience(text)

    # Build result
    result = {
        'total_tokens': len(doc),
        'sentences': len(list(doc.sents)),
        'name': name,
        'experience': experience,
        'email': email,
        'phone': phone,
        'skills': skills,
        'entities': entities
    }

    return result
