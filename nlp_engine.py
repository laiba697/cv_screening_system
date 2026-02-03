import spacy
import re
from spacy.matcher import PhraseMatcher

# ================= LOAD MODEL =================
nlp = spacy.load("en_core_web_md")

# ================= SKILLS LIST =================
skills_list = [
    "Python","Java","Machine Learning","Deep Learning","SQL",
    "HTML","CSS","JavaScript","TensorFlow","Keras","Pandas",
    "NumPy","Data Analysis","NLP","Computer Vision",
    "Photoshop","Illustrator","Figma","Canva","InDesign"
]

# PhraseMatcher for skills (CV + JD)
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
patterns = [nlp.make_doc(skill) for skill in skills_list]
matcher.add("SKILLS", patterns)

# ================= BASIC EXTRACTIONS =================

def extract_email(text):
    emails = re.findall(r'\S+@\S+', text)
    return emails[0] if emails else "Not Found"

def extract_phone(text):
    phones = re.findall(r'\+?\d[\d -]{8,12}\d', text)
    return phones[0] if phones else "Not Found"

def extract_name(text):
    for line in text.split("\n"):
        if line.strip():
            return line.strip()
    return "Not Found"

# ================= SKILLS EXTRACTION =================

def extract_skills(text):
    doc = nlp(text)
    matches = matcher(doc)
    found = set()
    for _, start, end in matches:
        found.add(doc[start:end].text)
    return list(found)

def extract_jd_skills(jd_text):
    doc = nlp(jd_text)
    matches = matcher(doc)
    return list(set([doc[start:end].text for _, start, end in matches]))

# ================= EDUCATION =================

education_keywords = [
    "bachelor", "master", "phd", "bs", "ms", "bsc", "msc", "mba",
    "college", "university"
]

def extract_education(text):
    edu = []
    for line in text.split("\n"):
        for kw in education_keywords:
            if kw in line.lower():
                edu.append(line.strip())
    return edu[:3]

# ================= EXPERIENCE =================

experience_keywords = [
    "year", "experience", "intern", "worked as",
    "developer", "engineer", "designer", "manager"
]

def extract_experience(text):
    exp = []
    for line in text.split("\n"):
        for kw in experience_keywords:
            if kw in line.lower():
                exp.append(line.strip())
    return exp[:3]

def calculate_years_of_experience(exp_lines):
    years = 0
    for line in exp_lines:
        matches = re.findall(r'\d+', line)
        if matches:
            years += int(matches[0])
    return years

# ================= ML SIMILARITY =================

def match_score(cv_text, jd_text):
    doc1 = nlp(cv_text)
    doc2 = nlp(jd_text)
    return doc1.similarity(doc2) * 100

# ================= DECISION ENGINE =================

def cv_jd_decision(cv_text, jd_text, required_experience=2):
    cv_skills = extract_skills(cv_text)
    jd_skills = extract_jd_skills(jd_text)
    cv_exp = extract_experience(cv_text)

    # Skill score
    if jd_skills:
        overlap = len(set(cv_skills).intersection(set(jd_skills)))
        skill_score = (overlap / len(jd_skills)) * 100
    else:
        skill_score = 0

    # Experience score
    years = calculate_years_of_experience(cv_exp)
    exp_score = min((years / required_experience) * 100, 100)

    # ML similarity
    ml_score = match_score(cv_text, jd_text)

    # Weighted final score
    final_score = (0.5 * skill_score) + (0.2 * exp_score) + (0.3 * ml_score)

    if final_score >= 75:
        decision = "Selected"
    elif final_score >= 50:
        decision = "Maybe"
    else:
        decision = "Rejected"

    return round(final_score, 2), decision

# ================= MAIN FUNCTION =================

def analyze_cv(cv_text, jd_text):
    result = {}

    result["Name"] = extract_name(cv_text)
    result["Email"] = extract_email(cv_text)
    result["Phone"] = extract_phone(cv_text)
    result["Skills"] = extract_skills(cv_text)
    result["Education"] = extract_education(cv_text)
    result["Experience"] = extract_experience(cv_text)

    score, decision = cv_jd_decision(cv_text, jd_text)

    result["Match Score"] = score
    result["Decision"] = decision

    return result
