"""Streamlit frontend for the Smart Job Description Analyzer."""
import os

import streamlit as st
from dotenv import load_dotenv

from analyzer import analyze_job
from ats_rules import calculate_ats_score
from pdf_utils import extract_resume_text, MAX_UPLOAD_BYTES
from schemas import JobAnalysis

load_dotenv(override=False)
try:
    if "GROQ_API_KEY" in st.secrets:
        os.environ["GROQ_API_KEY"] = st.secrets["GROQ_API_KEY"]
except Exception:
    pass

st.set_page_config(page_title="Smart JD Analyzer", page_icon="🧠", layout="wide")

st.title("🧠 Smart Job Description Analyzer")
st.caption(
    "Paste a job description, upload a PDF or DOCX resume, and get "
    "structured hiring insights plus an estimated compatibility score."
)

st.markdown(
    """
    <style>
    .score-card {border: 1px solid rgba(49,51,63,.2); border-radius: 12px; padding: 1rem;}
    .small-muted {color: #6b7280; font-size: 0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)

col_jd, col_resume = st.columns(2, gap="large")

with col_jd:
    st.subheader("📋 Job Description")
    job_description = st.text_area(
        "Paste the full JD here",
        height=420,
        placeholder="We are hiring a Senior Backend Engineer with 5+ years of Python, "
        "FastAPI, PostgreSQL, AWS...",
        label_visibility="collapsed",
    )

with col_resume:
    st.subheader("📄 Resume (optional)")
    resume_file = st.file_uploader(
        "Upload a PDF or DOCX resume",
        type=["pdf", "docx"],
        label_visibility="collapsed",
    )
    resume_text = ""
    if resume_file is not None:
        try:
            if resume_file.size > MAX_UPLOAD_BYTES:
                raise ValueError("Resume is too large. Maximum upload size is 5 MB.")
            resume_text = extract_resume_text(resume_file, resume_file.name)
            st.success(f"✅ Extracted {len(resume_text):,} characters.")
            with st.expander("Preview extracted text"):
                st.text(resume_text[:1500] + ("…" if len(resume_text) > 1500 else ""))
        except ValueError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Unexpected PDF error: {e}")

st.divider()
analyze_clicked = st.button(
    "🚀 Analyze", type="primary", use_container_width=True, disabled=not job_description
)

if analyze_clicked:
    if len(job_description.strip()) < 50:
        st.error("Please paste a job description of at least 50 characters.")
    else:
        ats_result = calculate_ats_score(resume_text, job_description)
        st.session_state["ats_result"] = ats_result
        st.session_state["had_resume"] = bool(resume_text)
        with st.spinner("Analyzing job description…"):
            try:
                result = analyze_job(job_description, resume_text)
                st.session_state["result"] = result
                st.session_state["had_resume"] = bool(resume_text)
            except Exception as e:
                st.warning(
                    "Optional AI extraction is unavailable. "
                    "The free ATS rule-based analysis remains available."
                )
                st.session_state.pop("result", None)

if "ats_result" in st.session_state and st.session_state.get("had_resume"):
    ats = st.session_state["ats_result"]
    st.divider()
    st.subheader("📊 ATS Compatibility Dashboard")
    st.caption(
        "Estimated compatibility score from transparent rule-based checks — "
        "not an official score from any employer or ATS vendor."
    )

    score = ats["overall_score"]
    c1, c2 = st.columns([1, 3], gap="large")
    with c1:
        st.metric("Estimated ATS Score", f"{score}/100")
        st.progress(score / 100)
    with c2:
        labels = {
            "resume_parsing_quality": "Resume parsing quality",
            "keyword_relevance": "Keyword relevance",
            "skills_relevance": "Skills relevance",
            "resume_structure": "Resume structure",
            "experience_relevance": "Experience relevance",
        }
        for key, label in labels.items():
            value = ats["breakdown"][key]
            st.write(f"**{label}: {value}/100**")
            st.progress(value / 100)

    left, right = st.columns(2)
    with left:
        st.markdown("#### 🎯 Matching skills")
        st.write(" ".join(f"`{item}`" for item in ats["matching_skills"]) or "No matching skills detected.")
        st.markdown("#### ✅ Matching keywords")
        st.write(" ".join(f"`{item}`" for item in ats["matching_keywords"]) or "No matching keywords detected.")
    with right:
        st.markdown("#### ⚠️ Missing skills")
        st.write(" ".join(f"`{item}`" for item in ats["missing_skills"]) or "No missing skills detected.")
        st.markdown("#### Missing keywords")
        st.write(" ".join(f"`{item}`" for item in ats["missing_keywords"]) or "No missing keywords detected.")

    st.markdown("#### 🧩 Resume formatting issues")
    if ats["formatting_issues"]:
        for issue in ats["formatting_issues"]:
            st.markdown(f"- {issue}")
    else:
        st.success("No major formatting issues detected.")

    st.markdown("#### 💡 Improvement recommendations")
    for suggestion in ats["suggestions"]:
        st.markdown(f"- {suggestion}")

if "result" in st.session_state:
    result: JobAnalysis = st.session_state["result"]
    had_resume = st.session_state.get("had_resume", False)

    st.divider()
    st.subheader("📊 Analysis Results")

    m1, m2, m3 = st.columns(3)
    m1.metric("Job Title", result.job_title)
    m2.metric("Experience Level", result.experience_level)
    m3.metric("Match Score", f"{result.match_score}/100" if had_resume else "—")

    st.markdown("#### ✅ Must-Have Skills")
    if result.must_have_skills:
        st.markdown(" ".join(f"`{s}`" for s in result.must_have_skills))
    else:
        st.info("No must-have skills detected.")

    st.markdown("#### 💡 Nice-to-Have Skills")
    if result.nice_to_have_skills:
        st.markdown(" ".join(f"`{s}`" for s in result.nice_to_have_skills))
    else:
        st.info("No nice-to-have skills detected.")

    if had_resume:
        st.markdown("#### ⚠️ Missing Skills")
        if result.missing_skills:
            st.markdown(" ".join(f"`{s}`" for s in result.missing_skills))
        else:
            st.success("No critical missing skills detected! 🎉")

        st.markdown("#### 🎯 Tailored Resume Tips")
        for tip in result.resume_tips:
            st.markdown(f"- {tip}")

    st.divider()
    st.download_button(
        "⬇️ Download JSON Report",
        data=result.model_dump_json(indent=2),
        file_name="job_analysis.json",
        mime="application/json",
        use_container_width=True,
    )
