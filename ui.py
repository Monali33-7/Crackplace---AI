import io

import streamlit as st
from pypdf import PdfReader

from app import graph
from skill_graph import learning_order, load_graph, prerequisites

st.set_page_config(page_title="CrackPlace AI", page_icon="🎯")
st.title("CrackPlace AI")
st.write("Paste a job description and upload your resume. The agent finds your skill gaps and writes a learning plan.")

jd = st.text_area("Job description", height=220)
resume_file = st.file_uploader("Resume (PDF)", type="pdf")

if st.button("Analyse", type="primary"):
    if not jd.strip() or resume_file is None:
        st.warning("Please add a job description and a PDF resume.")
    else:
        reader = PdfReader(io.BytesIO(resume_file.getvalue()))
        resume = "\n".join(page.extract_text() or "" for page in reader.pages)
        if not resume.strip():
            st.error("No text found in this PDF. Is it a scanned image?")
            st.stop()
        with st.spinner("Reading the job and your resume..."):
            result = graph.invoke({"jd": jd, "resume": resume})

        col1, col2 = st.columns(2)
        col1.metric("Skills the job needs", len(result["job_skills"]))
        col2.metric("Missing for you", len(result["missing_skills"]))

        st.subheader("Skills you already have")
        st.write(", ".join(result["my_skills"]) or "None found")

        ontology = load_graph()
        st.subheader("Learn in this order")
        for skill in learning_order(ontology, result["missing_skills"]):
            needs = prerequisites(ontology, skill)
            note = f" (after: {', '.join(needs)})" if needs else ""
            st.write(f"- **{skill}**{note}")

        st.subheader("Your roadmap")
        st.markdown(result["roadmap"])
