import streamlit as st
import pdfplumber
from docx import Document
from nlp_engine import analyze_cv

st.set_page_config(page_title="AI CV Screener", layout="wide")

# ========= CSS =========
st.markdown("""
<style>
.stApp {
    background:#f2f4f8;
}

/* Center Heading */
.center-heading {
    text-align:center;
    color:#000000;
    font-size:42px;
    font-weight:700;
    margin-bottom:10px;
}

.subtext {
    text-align:center;
    color:gray;
    margin-bottom:35px;
}

/* File uploader box */
[data-testid="stFileUploader"] {
    border: 2px dashed #0d6efd;
    padding: 35px;
    border-radius: 12px;
    text-align: center;
    background-color: #ffffff;
}

/* Skills tags */
.skill {
    display:inline-block;
    background:#0d6efd;
    color:white;
    padding:6px 12px;
    margin:4px;
    border-radius:8px;
    font-size:13px;
}
</style>
""", unsafe_allow_html=True)

# ========= MAIN CARD START =========
st.markdown('<div class="main-card">', unsafe_allow_html=True)

# ========= HEADER =========
st.markdown('<div class="center-heading">AI CV Screening System</div>', unsafe_allow_html=True)
st.markdown('<div class="subtext">Upload CV and paste Job Description to evaluate candidate fit</div>', unsafe_allow_html=True)

# ========= LAYOUT =========
left, right = st.columns([1.5, 1])

# -------- CV Upload --------
with left:
    st.subheader("Upload CV")
    cv_file = st.file_uploader(
        "Drag & Drop CV here or Click Browse",
        type=["pdf", "docx", "txt"]
    )

    if cv_file:
        st.success(f"✅ {cv_file.name} uploaded successfully")

# -------- JD --------
with right:
    st.subheader("Job Description")
    jd_text = st.text_area("Paste JD here", height=220)

st.markdown("---")

# -------- TEXT EXTRACTOR --------
def extract_text(file):
    if file.name.endswith(".pdf"):
        with pdfplumber.open(file) as pdf:
            return "\n".join([page.extract_text() for page in pdf.pages if page.extract_text()])
    elif file.name.endswith(".docx"):
        doc = Document(file)
        return "\n".join([para.text for para in doc.paragraphs])
    else:
        return file.read().decode("utf-8")

# -------- ANALYZE BUTTON --------
if st.button("Analyze CV", use_container_width=True):

    if cv_file and jd_text:
        with st.spinner("Analyzing CV..."):
            cv_text = extract_text(cv_file)
            result = analyze_cv(cv_text, jd_text)

        score = result["Match Score"]
        decision = result["Decision"]

        st.markdown(f"<h2 style='text-align:center;color:#0d6efd'>Match Score: {score}%</h2>", unsafe_allow_html=True)
        st.progress(int(score))

        color = {"Selected":"green","Maybe":"orange","Rejected":"red"}[decision]
        st.markdown(f"<h3 style='text-align:center;color:{color}'>{decision}</h3>", unsafe_allow_html=True)

        st.markdown("---")

        colA, colB = st.columns(2)

        with colA:
            st.subheader("Candidate Details")
            st.write(f"**Name:** {result['Name']}")
            st.write(f"**Email:** {result['Email']}")
            st.write(f"**Phone:** {result['Phone']}")

            st.subheader("Education")
            for edu in result["Education"]:
                st.write(f"- {edu}")

        with colB:
            st.subheader("Skills Detected")
            for skill in result["Skills"]:
                st.markdown(f'<span class="skill">{skill}</span>', unsafe_allow_html=True)

            st.subheader("Experience")
            for exp in result["Experience"]:
                st.write(f"- {exp}")

    else:
        st.warning("Please upload a CV and paste the Job Description.")

# ========= MAIN CARD END =========
st.markdown('</div>', unsafe_allow_html=True)
