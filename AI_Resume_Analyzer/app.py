
import streamlit as st
import pandas as pd
from pathlib import Path
from textwrap import dedent

from resume_parser import extract_text_from_pdf
from analyzer import extract_skills, estimate_experience
from job_recommender import load_jobs, recommend_jobs
from ai_feedback import generate_feedback


# =====================================================
# 1. PAGE CONFIGURATION
# =====================================================

BASE_DIR = Path(__file__).resolve().parent

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =====================================================
# 2. LOAD CUSTOM CSS
# =====================================================

css_file = BASE_DIR / "assets" / "style.css"

if css_file.exists():
    css = css_file.read_text(encoding="utf-8")
    st.markdown(
        f"<style>{css}</style>",
        unsafe_allow_html=True
    )


# =====================================================
# 3. SESSION STATE
# =====================================================

defaults = {
    "resume_text": "",
    "skills": [],
    "experience": "Not calculated",
    "results": pd.DataFrame(),
    "feedback": "",
    "resume_name": ""
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

if st.session_state.pop("go_to_upload", False):
    st.session_state["navigation"] = "Upload Resume"


# =====================================================
# 4. LOAD JOB DATASET
# =====================================================

try:
    jobs = load_jobs(BASE_DIR / "dataset" / "jobs.csv")

except Exception as error:
    st.error(f"Could not load jobs dataset: {error}")
    st.stop()


# =====================================================
# 5. HELPER FUNCTIONS
# =====================================================

def has_resume():
    return bool(st.session_state.resume_text.strip())


def show_page_heading(title, subtitle):
    st.markdown(
        f'<div class="page-title">{title}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="page-subtitle">{subtitle}</div>',
        unsafe_allow_html=True
    )


def show_no_resume():
    st.warning("Please upload your resume first.")

    if st.button("Go to Upload Resume", type="primary"):
        st.session_state.go_to_upload = True
        st.rerun()


# =====================================================
# 6. SIDEBAR NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown(
        dedent("""
        <div class="brand">
            <div class="brand-icon">AI</div>
            <div>
                <h2>ResumeAI</h2>
                <p>Smart Career Assistant</p>
            </div>
        </div>
        """),
        unsafe_allow_html=True
    )

    st.markdown("---")
    st.markdown("### MAIN MENU")

    page = st.radio(
        "Navigation",
        [
            "Dashboard",
            "Upload Resume",
            "Resume Analysis",
            "Skill Gap Analysis",
            "Job Recommendations",
            "AI Suggestions",
            "About Project"
        ],
        key="navigation",
        label_visibility="collapsed"
    )

    st.markdown("---")

    st.markdown(
        dedent("""
        <div class="sidebar-note">
            <h4>ResumeAI Assistant</h4>
            <p>
                Analyze your resume, discover skill gaps
                and explore career opportunities.
            </p>
        </div>
        """),
        unsafe_allow_html=True
    )

    st.caption("Academic Project | AI & Machine Learning")


# =====================================================
# 7. DASHBOARD
# =====================================================

if page == "Dashboard":

    show_page_heading(
        "Welcome to ResumeAI 👋",
        "Your intelligent assistant for resume analysis and career opportunities."
    )

    
    # Welcome banner - Native Streamlit version

    with st.container(border=True):
        st.caption("✨ AI POWERED CAREER PLATFORM")

        st.title(
            "Build a stronger resume."
        )

        st.header(
            "Find your next opportunity."
        )

        st.write(
            "Analyze your skills, discover missing skills "
            "and find suitable job roles."
        )

        st.button(
            "Get Started →",
            type="primary",
            on_click=lambda: st.session_state.update(
                {"navigation": "Upload Resume"}
            )
        )


    # Resume overview
    st.markdown("### Your Resume Overview")

    if has_resume():

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Skills Identified",
            len(st.session_state.skills)
        )

        c2.metric(
            "Estimated Experience",
            st.session_state.experience
        )

        c3.metric(
            "Job Matches",
            len(st.session_state.results)
        )

        st.success(
            f"Resume loaded: {st.session_state.resume_name}"
        )

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric("Skills Identified", "—")
        c2.metric("Experience", "—")
        c3.metric("Job Matches", "—")

        st.info(
            "Upload your resume to view your personal analysis."
        )

    # Feature cards
    st.markdown("### Explore Features")

    cards = [
        ("01", "Upload Resume",
         "Upload your PDF resume for analysis."),

        ("02", "Resume Analysis",
         "Explore your skills and experience."),

        ("03", "Skill Gap Analysis",
         "Discover skills you need to improve."),

        ("04", "Job Recommendations",
         "Find roles matching your profile."),

        ("05", "AI Suggestions",
         "Get suggestions to improve your resume.")
    ]

    columns = st.columns(3)

    for i, (number, title, description) in enumerate(cards):

        with columns[i % 3]:

            card_html = dedent(f"""
            <div class="feature-card">
                <span class="feature-number">{number}</span>
                <h3>{title}</h3>
                <p>{description}</p>
            </div>
            """)

            st.markdown(
                card_html,
                unsafe_allow_html=True
            )


# =====================================================
# 8. UPLOAD RESUME
# =====================================================

elif page == "Upload Resume":

    show_page_heading(
        "Upload Your Resume",
        "Upload a PDF file to begin your AI-powered resume analysis."
    )

    st.markdown("### Select Your Resume")

    uploaded_file = st.file_uploader(
        "Choose your resume PDF",
        type=["pdf"],
        help="Upload a text-based PDF resume."
    )

    if uploaded_file:

        st.info(f"Selected file: {uploaded_file.name}")

        if st.button(
            "Analyze My Resume",
            type="primary",
            use_container_width=True
        ):

            with st.spinner("Analyzing your resume..."):

                try:

                    resume_text = extract_text_from_pdf(
                        uploaded_file.getvalue()
                    )

                    if not resume_text.strip():

                        st.error(
                            "No readable text found. Please upload "
                            "a text-based PDF. Scanned image-only "
                            "PDFs are not supported by the current parser."
                        )

                    else:

                        skills = extract_skills(resume_text)

                        experience = estimate_experience(
                            resume_text
                        )

                        results = recommend_jobs(
                            resume_text,
                            jobs,
                            top_n=10
                        )

                        # Save data in session state
                        st.session_state.resume_text = resume_text
                        st.session_state.skills = skills
                        st.session_state.experience = experience
                        st.session_state.results = results
                        st.session_state.feedback = ""
                        st.session_state.resume_name = uploaded_file.name

                        st.success(
                            "Your resume has been analyzed successfully!"
                        )

                        st.balloons()

                except Exception as error:

                    st.error(f"An error occurred: {error}")

    st.markdown("---")
    st.markdown("### How It Works")

    c1, c2, c3 = st.columns(3)

    with c1:
        st.markdown("**01 — Upload**")
        st.write("Select your PDF resume.")

    with c2:
        st.markdown("**02 — Analyze**")
        st.write("Extract skills and experience.")

    with c3:
        st.markdown("**03 — Discover**")
        st.write("Explore job matches and suggestions.")


# =====================================================
# 9. RESUME ANALYSIS
# =====================================================

elif page == "Resume Analysis":

    show_page_heading(
        "Resume Analysis",
        "Understand your resume information and extracted skills."
    )

    if not has_resume():

        show_no_resume()

    else:

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Total Skills",
            len(st.session_state.skills)
        )

        c2.metric(
            "Experience",
            st.session_state.experience
        )

        c3.metric(
            "Recommended Roles",
            len(st.session_state.results)
        )

        st.markdown("### Extracted Skills")

        if st.session_state.skills:

            skill_columns = st.columns(3)

            for i, skill in enumerate(
                sorted(st.session_state.skills)
            ):

                with skill_columns[i % 3]:

                    st.markdown(
                        f'<div class="skill-chip">✓ {skill}</div>',
                        unsafe_allow_html=True
                    )

        else:

            st.warning(
                "No skills from the current skill dictionary were detected."
            )

        st.markdown("### Skills Overview")

        if st.session_state.skills:

            skill_data = pd.DataFrame({
                "Skill": sorted(st.session_state.skills),
                "Detected": [1] * len(st.session_state.skills)
            })

            st.bar_chart(
                skill_data.set_index("Skill")
            )

        with st.expander("View Extracted Resume Text"):

            st.text_area(
                "Resume Content",
                st.session_state.resume_text,
                height=250
            )


# =====================================================
# 10. SKILL GAP ANALYSIS
# =====================================================

elif page == "Skill Gap Analysis":

    show_page_heading(
        "Skill Gap Analysis",
        "Compare your current skills with the requirements of a selected job."
    )

    if not has_resume():

        show_no_resume()

    elif st.session_state.results.empty:

        st.info(
            "No job recommendations are available for this resume."
        )

    else:

        role_list = st.session_state.results["role"].tolist()

        selected_role = st.selectbox(
            "Select your target job role",
            role_list,
            key="gap_role"
        )

        selected = st.session_state.results[
            st.session_state.results["role"] == selected_role
        ].iloc[0]

        matched = selected["matched_skills"]
        missing = selected["missing_skills"]

        c1, c2 = st.columns(2)

        with c1:

            st.markdown("### ✓ Your Matched Skills")

            if matched:

                for skill in matched:

                    st.markdown(
                        f'<div class="matched-skill">✓ {skill}</div>',
                        unsafe_allow_html=True
                    )

            else:

                st.write("No matching skills found.")

        with c2:

            st.markdown("### + Skills to Improve")

            if missing:

                for skill in missing:

                    st.markdown(
                        f'<div class="missing-skill">+ {skill}</div>',
                        unsafe_allow_html=True
                    )

            else:

                st.success(
                    "No missing skills identified in this sample dataset."
                )

        st.markdown("### Estimated Job Match")

        score = int(selected["match_score"])

        st.progress(
            min(max(score, 0), 100)
        )

        st.metric(
            "Match Percentage",
            f"{score}%"
        )


# =====================================================
# 11. JOB RECOMMENDATIONS
# =====================================================

elif page == "Job Recommendations":

    show_page_heading(
        "Job Recommendations",
        "Explore job roles based on your resume and detected skills."
    )

    if not has_resume():

        show_no_resume()

    elif st.session_state.results.empty:

        st.info("No job recommendations available.")

    else:

        st.markdown("### Your Top Job Matches")

        for _, job in st.session_state.results.iterrows():

            with st.container(border=True):

                left, right = st.columns([3, 1])

                with left:

                    st.markdown(f"### {job['role']}")

                    st.caption(
                        f"📍 {job['location']} | Level: {job['level']}"
                    )

                    st.write(
                        "**Required skills:**",
                        job["skills"]
                    )

                    if job["missing_skills"]:

                        st.write(
                            "**Skills to build:**",
                            ", ".join(job["missing_skills"])
                        )

                with right:

                    st.metric(
                        "Estimated Match",
                        f"{job['match_score']}%"
                    )

                    st.progress(
                        min(
                            max(int(job["match_score"]), 0),
                            100
                        )
                    )


# =====================================================
# 12. AI SUGGESTIONS
# =====================================================

elif page == "AI Suggestions":

    show_page_heading(
        "AI Resume Suggestions",
        "Get improvement suggestions based on your selected career role."
    )

    if not has_resume():

        show_no_resume()

    elif st.session_state.results.empty:

        st.info("No job role is available for feedback.")

    else:

        role_list = st.session_state.results["role"].tolist()

        selected_role = st.selectbox(
            "Choose a target job role",
            role_list,
            key="feedback_role"
        )

        selected = st.session_state.results[
            st.session_state.results["role"] == selected_role
        ].iloc[0]

        st.markdown("### Your Selected Career Role")
        st.markdown(f"## {selected_role}")

        if st.button(
            "Generate AI Suggestions",
            type="primary"
        ):

            with st.spinner(
                "Generating resume improvement suggestions..."
            ):

                try:

                    feedback = generate_feedback(
                        resume_text=st.session_state.resume_text,
                        role=selected_role,
                        matched_skills=selected["matched_skills"],
                        missing_skills=selected["missing_skills"]
                    )

                    st.session_state.feedback = feedback

                except Exception as error:

                    st.error(
                        f"Could not generate feedback: {error}"
                    )

        if st.session_state.feedback:

            st.markdown("### Recommendations")

            st.markdown(
                dedent(f"""
                <div class="feedback-card">
                    {st.session_state.feedback}
                </div>
                """),
                unsafe_allow_html=True
            )


# =====================================================
# 13. ABOUT PROJECT
# =====================================================

elif page == "About Project":

    show_page_heading(
        "About This Project",
        "Learn about the AI Resume Analyzer and Job Recommendation System."
    )

    st.markdown(
        dedent("""
        <div class="hero">

            <span class="hero-label">
                ACADEMIC AI PROJECT
            </span>

            <h1>
                AI Resume Analyzer &<br>
                Job Recommendation System
            </h1>

            <p>
                A Python-based application that extracts resume
                information, identifies skills and recommends
                suitable job roles.
            </p>

        </div>
        """),
        unsafe_allow_html=True
    )

    st.markdown("### Project Objectives")

    st.write("""
    - Extract readable information from PDF resumes.
    - Identify skills using a skill dictionary.
    - Estimate experience from resume text.
    - Compare candidate skills with sample job requirements.
    - Recommend relevant job roles.
    - Generate resume improvement suggestions.
    """)

    st.markdown("### Technology Stack")

    tech = [
        ("Python", "Core programming language"),
        ("Streamlit", "Frontend and web application"),
        ("Pandas", "Dataset processing"),
        ("PyMuPDF", "PDF text extraction"),
        ("Scikit-learn", "Available for machine learning extensions"),
        ("Generative AI", "Optional AI feedback integration")
    ]

    for name, description in tech:

        tech_html = dedent(f"""
        <div class="tech-card">
            <b>{name}</b><br>
            {description}
        </div>
        """)

        st.markdown(
            tech_html,
            unsafe_allow_html=True
        )

    st.info(
        "This is an academic demonstration. Job data is based "
        "on the provided sample dataset. Match scores are estimates, "
        "not official ATS scores or hiring decisions."
    )

    st.markdown("### Privacy")

    st.write(
        "Resume files are processed by the application. "
        "Avoid uploading sensitive documents to a public or shared deployment."
    )


# =====================================================
# 14. FOOTER
# =====================================================

st.markdown("---")

st.markdown(
    dedent("""
    <div class="footer">
        ResumeAI | AI Resume Analyzer & Job Recommendation System
    </div>
    """),
    unsafe_allow_html=True
)
