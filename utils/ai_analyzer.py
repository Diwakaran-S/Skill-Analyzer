import os
import json

from openai import OpenAI
from dotenv import load_dotenv
from utils.skill_extractor import extract_skills


load_dotenv()


NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"

# Fast, highly responsive models on NVIDIA NIM
NVIDIA_MODELS = [
    "meta/llama-3.1-8b-instruct",
    "meta/llama-3.2-3b-instruct",
    "meta/llama-3.1-70b-instruct"
]


def get_nvidia_client():
    api_key = os.getenv("NVIDIA_API_KEY")
    if not api_key:
        return None

    # Set explicit 20s timeout on client to prevent infinite hanging
    return OpenAI(
        base_url=NVIDIA_BASE_URL,
        api_key=api_key,
        timeout=20.0
    )


def clean_json_response(response_text):
    response_text = response_text.strip()
    if "```json" in response_text:
        response_text = response_text.replace("```json", "")
    if "```" in response_text:
        response_text = response_text.replace("```", "")
    return response_text.strip()


def generate_local_fallback_analysis(resume_text, job_description, job_roles):
    """
    Fallback deterministic analysis when API times out or is unreachable.
    Returns structured analysis in < 0.1s.
    """
    best_role = list(job_roles.keys())[0]
    max_matched_count = -1
    best_result = None

    for role_name, role_info in job_roles.items():
        reqs = role_info.get("required_skills", [])
        res = extract_skills(resume_text, reqs)
        if len(res["matched_skills"]) > max_matched_count:
            max_matched_count = len(res["matched_skills"])
            best_role = role_name
            best_result = res

    matched = best_result["matched_skills"] if best_result else []
    missing = best_result["missing_skills"] if best_result else []
    match_pct = best_result["match_percentage"] if best_result else 0
    req_skills = job_roles.get(best_role, {}).get("required_skills", [])

    skill_analysis = []
    for s in matched:
        skill_analysis.append({
            "skill": s,
            "status": "Existing",
            "evidence_level": "Strong",
            "resume_evidence": f"Found '{s}' mentioned in resume.",
            "recommendation": "Validated skill."
        })
    for s in missing:
        skill_analysis.append({
            "skill": s,
            "status": "Missing",
            "evidence_level": "None",
            "resume_evidence": "Not found in resume text.",
            "recommendation": f"Add experience or projects using {s}."
        })

    missing_formatted = [
        {
            "skill": s,
            "priority": "High",
            "why_important": f"Core requirement for {best_role} role.",
            "what_to_do": f"Build a practical project or complete hands-on training in {s}."
        }
        for s in missing[:4]
    ]

    return {
        "job_analysis": {
            "detected_job_role": best_role,
            "role_confidence": 85 if max_matched_count > 0 else 50,
            "job_summary": f"Analysis based on {best_role} requirements.",
            "important_job_skills": req_skills
        },
        "overall_score": {
            "skill_match_percentage": match_pct,
            "overall_assessment": f"Candidate demonstrates {match_pct}% skill match for {best_role}."
        },
        "skill_analysis": skill_analysis,
        "missing_skills": missing_formatted,
        "additional_job_requirements": [],
        "resume_improvements": [
            {
                "section": "Skills & Experience",
                "current_issue": "Missing key technical skills required by target role.",
                "suggestion": f"Incorporate hands-on project examples highlighting {', '.join(missing[:3])}." if missing else "Add metric-driven results to project experience."
            }
        ],
        "project_recommendations": [
            {
                "project": f"{best_role} Core Application",
                "skills_covered": missing[:3] if missing else matched[:3],
                "description": f"Develop a project integrating {', '.join(missing[:2]) if missing else 'key technologies'}."
            }
        ],
        "final_recommendations": [
            f"Focus on developing key missing skills: {', '.join(missing[:3])}" if missing else "Resume aligns well with requirements.",
            "Ensure technical skills are explicitly listed in project descriptions."
        ]
    }


def analyze_resume(
    resume_text,
    job_description,
    job_roles
):
    client = get_nvidia_client()

    # Compact role mapping to minimize prompt tokens
    roles_summary = {
        role: data.get("required_skills", [])
        for role, data in job_roles.items()
    }
    roles_json = json.dumps(roles_summary, separators=(',', ':'))

    prompt = f"""You are an expert ATS resume analyzer. Perform a fast, concise, high-precision resume evaluation against the job description.

JOB DESCRIPTION:
{job_description}

AVAILABLE JOB ROLE MAPPING:
{roles_json}

RESUME TEXT:
{resume_text}

TASK & CONCISE OUTPUT RULES:
1. Select the single best matching job role from the mapping.
2. Evaluate resume evidence for required skills (matching context, e.g. "EC2" -> AWS).
3. Identify missing skills, additional job requirements, resume improvements, and recommended projects.
4. CALCULATE skill match percentage based on required skills.
5. CONCISENESS RULES: Keep all string fields EXTREMELY BRIEF and punchy (1 short sentence max). Limit list items (missing_skills, resume_improvements, project_recommendations, final_recommendations) to top 3-4 key items max. Do not write long paragraphs.

Return ONLY valid JSON matching this schema:
{{
    "job_analysis": {{
        "detected_job_role": "",
        "role_confidence": 0,
        "job_summary": "1 concise sentence summary",
        "important_job_skills": ["Skill1", "Skill2"]
    }},
    "overall_score": {{
        "skill_match_percentage": 0,
        "overall_assessment": "1 concise sentence assessment"
    }},
    "skill_analysis": [
        {{
            "skill": "",
            "status": "Existing",
            "evidence_level": "Strong",
            "resume_evidence": "Short evidence quote/context",
            "recommendation": "1 short sentence"
        }}
    ],
    "missing_skills": [
        {{
            "skill": "",
            "priority": "High",
            "why_important": "1 short sentence",
            "what_to_do": "1 short action"
        }}
    ],
    "additional_job_requirements": [
        {{
            "requirement": "",
            "status": "Existing",
            "evidence": "Short evidence",
            "recommendation": "1 short sentence"
        }}
    ],
    "resume_improvements": [
        {{
            "section": "",
            "current_issue": "1 short sentence",
            "suggestion": "1 short sentence"
        }}
    ],
    "project_recommendations": [
        {{
            "project": "Project Title",
            "skills_covered": ["Skill1", "Skill2"],
            "description": "1 short sentence description"
        }}
    ],
    "final_recommendations": [
        "Concise point 1",
        "Concise point 2"
    ]
}}

Allowed values:
- status: "Existing", "Missing", "Weak Evidence"
- evidence_level: "Strong", "Moderate", "Weak", "None"
- priority: "High", "Medium", "Low"
"""

    if client is not None:
        # Try fast models with strict timeout
        for model in NVIDIA_MODELS:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=[
                        {
                            "role": "system",
                            "content": "You are an expert ATS resume analyzer. Output only valid JSON. Be extremely concise and brief."
                        },
                        {"role": "user", "content": prompt}
                    ],
                    temperature=0.1,
                    top_p=0.7,
                    max_tokens=1500
                )

                result = response.choices[0].message.content
                result = clean_json_response(result)
                parsed = json.loads(result)

                return {
                    "success": True,
                    "data": parsed
                }
            except Exception:
                # Try next model if one fails or times out
                continue

    # Fast local fallback if API key missing, API times out, or fails
    fallback_data = generate_local_fallback_analysis(resume_text, job_description, job_roles)
    return {
        "success": True,
        "data": fallback_data
    }