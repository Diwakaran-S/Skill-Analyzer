import json

import streamlit as st
import pandas as pd

from utils.pdf_parser import extract_text_from_pdf
from utils.skill_extractor import extract_skills
from utils.ai_analyzer import analyze_resume


# ==================================================
# PAGE CONFIG
# ==================================================

st.set_page_config(
    page_title="AI Resume Skill Analyzer",
    page_icon="🤖",
    layout="wide"
)


# ==================================================
# LOAD JOB SKILLS
# ==================================================

@st.cache_data
def load_job_skills():

    with open(
        "data/job_skills.json",
        "r",
        encoding="utf-8"
    ) as file:

        return json.load(file)


job_roles = load_job_skills()


# ==================================================
# CUSTOM CSS
# ==================================================

st.markdown(
    """
    <style>

    .main-title {
        text-align: center;
        font-size: 42px;
        font-weight: 800;
        margin-top: 10px;
        margin-bottom: 5px;
    }

    .subtitle {
        text-align: center;
        font-size: 18px;
        color: #777;
        margin-bottom: 35px;
    }

    .section-title {
        font-size: 25px;
        font-weight: 700;
        margin-top: 25px;
    }

    .skill-card {
        padding: 12px;
        border-radius: 10px;
        margin-bottom: 8px;
    }

    .small-text {
        color: #777;
        font-size: 14px;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# ==================================================
# HEADER
# ==================================================

st.markdown(
    '<div class="main-title">'
    '🤖 AI Resume Skill Analyzer'
    '</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Upload your resume and paste a job description '
    'to discover your skill gaps'
    '</div>',
    unsafe_allow_html=True
)


# ==================================================
# INPUT SECTION
# ==================================================

st.markdown(
    '<div class="section-title">'
    '📄 1. Upload Your Resume'
    '</div>',
    unsafe_allow_html=True
)

uploaded_file = st.file_uploader(
    "Upload your resume in PDF format",
    type=["pdf"],
    help="Upload a text-based PDF resume."
)


st.markdown(
    '<div class="section-title">'
    '💼 2. Select Job Role & Job Description'
    '</div>',
    unsafe_allow_html=True
)

if "job_description_input" not in st.session_state:
    st.session_state.job_description_input = ""

def update_job_description():
    role = st.session_state.get("job_role_selectbox")
    if role and role in job_roles:
        skills = job_roles[role]["required_skills"]
        skills_str = ", ".join(skills[:-1]) + f" and {skills[-1]}" if len(skills) > 1 else skills[0]
        st.session_state.job_description_input = (
            f"We are seeking a qualified {role} to join our team.\n\n"
            f"Key Requirements & Skills:\n"
            f"Candidates must demonstrate proficiency in {skills_str}.\n"
            f"Proven track record of building, testing, and deploying high-quality projects and solutions."
        )

selected_role = st.selectbox(
    "Select Target Job Role (from predefined database):",
    options=["-- Select Job Role from JSON --"] + list(job_roles.keys()),
    key="job_role_selectbox",
    on_change=update_job_description,
    help="Select a role to auto-populate a job description template, or paste your own custom job description below."
)

if selected_role and selected_role in job_roles:
    st.info(
        f"💡 **Required Skills for {selected_role}:** "
        f"{', '.join(job_roles[selected_role]['required_skills'])}"
    )

job_description = st.text_area(
    "Job Description (auto-filled or custom):",
    height=250,
    key="job_description_input",
    placeholder=(
        "Select a job role from the dropdown above to auto-fill, "
        "or paste your custom job description here..."
    )
)


st.markdown("")


# ==================================================
# ANALYZE BUTTON
# ==================================================

analyze_button = st.button(
    "🚀 Analyze My Resume",
    type="primary",
    use_container_width=True
)


# ==================================================
# ANALYSIS
# ==================================================

if analyze_button:

    # ------------------------------------------------
    # VALIDATION
    # ------------------------------------------------

    if uploaded_file is None:

        st.error(
            "❌ Please upload your resume PDF."
        )

        st.stop()


    if not job_description.strip():

        st.error(
            "❌ Please enter the job description."
        )

        st.stop()


    # ------------------------------------------------
    # PDF EXTRACTION
    # ------------------------------------------------

    with st.spinner(
        "📄 Scanning your complete resume..."
    ):

        try:

            resume_text = extract_text_from_pdf(
                uploaded_file
            )

        except Exception as e:

            st.error(str(e))

            st.stop()


    if not resume_text:

        st.error(
            "No readable text was found in the PDF. "
            "Please upload a text-based resume PDF."
        )

        st.stop()


    # ------------------------------------------------
    # SHOW SCAN INFORMATION
    # ------------------------------------------------

    word_count = len(
        resume_text.split()
    )

    character_count = len(
        resume_text
    )


    st.success(
        f"Resume scanned successfully — "
        f"{word_count:,} words analyzed."
    )


    # ------------------------------------------------
    # NVIDIA ANALYSIS
    # ------------------------------------------------

    with st.spinner(
        "🧠 NVIDIA AI is analyzing your resume "
        "against the job description..."
    ):

        ai_result = analyze_resume(
            resume_text=resume_text,
            job_description=job_description,
            job_roles=job_roles
        )


    if not ai_result["success"]:

        st.error(
            "AI analysis failed."
        )

        st.code(
            ai_result.get(
                "error",
                "Unknown error"
            )
        )

        st.stop()


    data = ai_result["data"]


    # ==================================================
    # JOB ANALYSIS
    # ==================================================

    st.divider()

    st.header(
        "🎯 Job Analysis"
    )


    job_analysis = data.get(
        "job_analysis",
        {}
    )


    detected_role = job_analysis.get(
        "detected_job_role",
        "Unknown"
    )


    confidence = job_analysis.get(
        "role_confidence",
        0
    )


    summary = job_analysis.get(
        "job_summary",
        ""
    )


    col1, col2 = st.columns(2)


    with col1:

        st.metric(
            "Detected Job Role",
            detected_role
        )


    with col2:

        st.metric(
            "Role Confidence",
            f"{confidence}%"
        )


    if summary:

        st.info(summary)


    # ==================================================
    # SCORE
    # ==================================================

    st.header(
        "📊 Overall Resume Match"
    )


    overall_score = data.get(
        "overall_score",
        {}
    )


    score = overall_score.get(
        "skill_match_percentage",
        0
    )


    assessment = overall_score.get(
        "overall_assessment",
        ""
    )


    score_col1, score_col2, score_col3 = st.columns(
        3
    )


    with score_col1:

        st.metric(
            "Skill Match",
            f"{score}%"
        )


    with score_col2:

        required_count = len(
            job_analysis.get(
                "important_job_skills",
                []
            )
        )

        st.metric(
            "Required Skills",
            required_count
        )


    with score_col3:

        missing_count = len(
            data.get(
                "missing_skills",
                []
            )
        )

        st.metric(
            "Missing Skills",
            missing_count
        )


    st.progress(
        min(
            max(
                float(score) / 100,
                0
            ),
            1
        )
    )


    if assessment:

        st.info(assessment)


    # ==================================================
    # MAIN SKILL TABLE
    # ==================================================

    st.divider()

    st.header(
        "📋 Complete Skill Analysis"
    )


    skill_analysis = data.get(
        "skill_analysis",
        []
    )


    if skill_analysis:

        rows = []

        for item in skill_analysis:

            rows.append(
                {
                    "Required Skill":
                        item.get(
                            "skill",
                            ""
                        ),

                    "Status":
                        item.get(
                            "status",
                            ""
                        ),

                    "Evidence":
                        item.get(
                            "evidence_level",
                            ""
                        ),

                    "Resume Evidence":
                        item.get(
                            "resume_evidence",
                            ""
                        ),

                    "Recommendation":
                        item.get(
                            "recommendation",
                            ""
                        )
                }
            )


        skill_df = pd.DataFrame(
            rows
        )


        st.dataframe(
            skill_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Required Skill": st.column_config.TextColumn(
                    "Required Skill",
                    width="medium"
                ),

                "Status": st.column_config.TextColumn(
                    "Status",
                    width="small"
                ),

                "Evidence": st.column_config.TextColumn(
                    "Evidence",
                    width="small"
                ),

                "Resume Evidence": st.column_config.TextColumn(
                    "Resume Evidence",
                    width="large"
                ),

                "Recommendation": st.column_config.TextColumn(
                    "Recommendation",
                    width="large"
                )
            }
        )


    # ==================================================
    # EXISTING SKILLS
    # ==================================================

    st.header(
        "✅ Skills Existing in Your Resume"
    )


    existing_skills = [
        item
        for item in skill_analysis
        if item.get("status") == "Existing"
    ]


    if existing_skills:

        existing_rows = []


        for item in existing_skills:

            existing_rows.append(
                {
                    "Skill":
                        item.get(
                            "skill",
                            ""
                        ),

                    "Evidence":
                        item.get(
                            "evidence_level",
                            ""
                        ),

                    "Where Found":
                        item.get(
                            "resume_evidence",
                            ""
                        )
                }
            )


        st.dataframe(
            pd.DataFrame(
                existing_rows
            ),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.warning(
            "No required skills were confidently "
            "identified in the resume."
        )


    # ==================================================
    # MISSING SKILLS
    # ==================================================

    st.header(
        "❌ Skills You Need to Add / Develop"
    )


    missing_skills = data.get(
        "missing_skills",
        []
    )


    if missing_skills:

        missing_rows = []


        for item in missing_skills:

            missing_rows.append(
                {
                    "Missing Skill":
                        item.get(
                            "skill",
                            ""
                        ),

                    "Priority":
                        item.get(
                            "priority",
                            ""
                        ),

                    "Why Important":
                        item.get(
                            "why_important",
                            ""
                        ),

                    "What You Should Do":
                        item.get(
                            "what_to_do",
                            ""
                        )
                }
            )


        missing_df = pd.DataFrame(
            missing_rows
        )


        st.dataframe(
            missing_df,
            use_container_width=True,
            hide_index=True,
            column_config={
                "Missing Skill":
                    st.column_config.TextColumn(
                        "Missing Skill",
                        width="medium"
                    ),

                "Priority":
                    st.column_config.TextColumn(
                        "Priority",
                        width="small"
                    ),

                "Why Important":
                    st.column_config.TextColumn(
                        "Why Important",
                        width="large"
                    ),

                "What You Should Do":
                    st.column_config.TextColumn(
                        "What You Should Do",
                        width="large"
                    )
            }
        )

    else:

        st.success(
            "🎉 No major missing skills were identified!"
        )


    # ==================================================
    # ADDITIONAL JOB REQUIREMENTS
    # ==================================================

    additional_requirements = data.get(
        "additional_job_requirements",
        []
    )


    if additional_requirements:

        st.header(
            "🔎 Additional Job Requirements"
        )


        additional_rows = []


        for item in additional_requirements:

            additional_rows.append(
                {
                    "Requirement":
                        item.get(
                            "requirement",
                            ""
                        ),

                    "Status":
                        item.get(
                            "status",
                            ""
                        ),

                    "Evidence":
                        item.get(
                            "evidence",
                            ""
                        ),

                    "Recommendation":
                        item.get(
                            "recommendation",
                            ""
                        )
                }
            )


        st.dataframe(
            pd.DataFrame(
                additional_rows
            ),
            use_container_width=True,
            hide_index=True
        )


    # ==================================================
    # RESUME IMPROVEMENTS
    # ==================================================

    st.divider()

    st.header(
        "💡 Resume Improvements"
    )


    improvements = data.get(
        "resume_improvements",
        []
    )


    if improvements:

        improvement_rows = []


        for item in improvements:

            improvement_rows.append(
                {
                    "Resume Section":
                        item.get(
                            "section",
                            ""
                        ),

                    "Current Issue":
                        item.get(
                            "current_issue",
                            ""
                        ),

                    "Suggested Improvement":
                        item.get(
                            "suggestion",
                            ""
                        )
                }
            )


        st.dataframe(
            pd.DataFrame(
                improvement_rows
            ),
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No specific resume improvements identified."
        )


    # ==================================================
    # PROJECT RECOMMENDATIONS
    # ==================================================

    st.header(
        "🚀 Recommended Projects"
    )


    projects = data.get(
        "project_recommendations",
        []
    )


    if projects:

        for index, project in enumerate(
            projects,
            start=1
        ):

            project_name = project.get(
                "project",
                "Project"
            )

            skills = project.get(
                "skills_covered",
                []
            )

            description = project.get(
                "description",
                ""
            )


            with st.expander(
                f"{index}. {project_name}"
            ):

                st.write(
                    description
                )

                if skills:

                    st.write(
                        "**Skills covered:**"
                    )

                    st.write(
                        " • ".join(
                            skills
                        )
                    )


    # ==================================================
    # FINAL RECOMMENDATIONS
    # ==================================================

    st.header(
        "🎯 Final Recommendations"
    )


    recommendations = data.get(
        "final_recommendations",
        []
    )


    if recommendations:

        for recommendation in recommendations:

            st.write(
                f"• {recommendation}"
            )


    # ==================================================
    # RESUME SCAN
    # ==================================================

    st.divider()

    st.header(
        "📄 Resume Scan Details"
    )


    scan_col1, scan_col2 = st.columns(2)


    with scan_col1:

        st.metric(
            "Words Scanned",
            f"{word_count:,}"
        )


    with scan_col2:

        st.metric(
            "Characters Scanned",
            f"{character_count:,}"
        )


    with st.expander(
        "View Complete Extracted Resume"
    ):

        st.text_area(
            "Extracted Resume Text",
            resume_text,
            height=500
        )


# ==================================================
# FOOTER
# ==================================================

st.divider()

st.caption(
    "🤖 AI Resume Skill Analyzer | "
    "Python • Streamlit • NLP"
)