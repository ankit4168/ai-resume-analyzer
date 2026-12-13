import streamlit as st
from analyzer import extract_text, analyze

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄")
st.title("📄 AI Resume Analyzer")

resume_file = st.file_uploader("Resume upload karein (PDF/TXT)", type=["pdf", "txt"])
job_desc = st.text_area("Job Description (optional)", height=150)

if st.button("Analyze") and resume_file:
    text = extract_text(resume_file)
    res = analyze(text, job_desc)

    col1, col2 = st.columns(2)
    col1.metric("Resume Score", f"{res['resume_score']}/100")
    if "match_score" in res:
        col2.metric("Job Match", f"{res['match_score']}%")

    st.subheader("Skills Found")
    st.write(", ".join(res["skills_found"]) or "Koi skill nahi mili")

    st.subheader("Suggestions")
    for s in res["suggestions"] or ["Resume achha hai! 👍"]:
        st.write("•", s)
elif st.button("Analyze (no file)"):
    st.warning("Pehle resume upload karein.")
