import re


SKILL_VARIATIONS = {

    "JavaScript": [
        "javascript",
        "java script",
        "js"
    ],

    "TypeScript": [
        "typescript",
        "type script",
        "ts"
    ],

    "React": [
        "react",
        "reactjs",
        "react.js"
    ],

    "Next.js": [
        "next.js",
        "nextjs",
        "next js"
    ],

    "Node.js": [
        "node.js",
        "nodejs",
        "node js"
    ],

    "Express.js": [
        "express.js",
        "expressjs",
        "express js"
    ],

    "MongoDB": [
        "mongodb",
        "mongo db",
        "mongo"
    ],

    "PostgreSQL": [
        "postgresql",
        "postgres"
    ],

    "Scikit-learn": [
        "scikit-learn",
        "sklearn",
        "scikit learn"
    ],

    "Machine Learning": [
        "machine learning",
        "machine-learning",
        "ml"
    ],

    "Deep Learning": [
        "deep learning",
        "deep-learning",
        "dl"
    ],

    "Natural Language Processing": [
        "natural language processing",
        "nlp"
    ],

    "NLP": [
        "natural language processing",
        "nlp"
    ],

    "REST API": [
        "rest api",
        "restful api",
        "restful",
        "rest api development"
    ],

    "AWS": [
        "aws",
        "amazon web services"
    ],

    "Generative AI": [
        "generative ai",
        "gen ai",
        "genai"
    ],

    "LLM": [
        "llm",
        "large language model",
        "large language models"
    ],

    "CI/CD": [
        "ci/cd",
        "ci cd",
        "continuous integration",
        "continuous deployment"
    ],

    "Power BI": [
        "power bi",
        "powerbi"
    ],

    "TensorFlow": [
        "tensorflow",
        "tensor flow"
    ],

    "PyTorch": [
        "pytorch",
        "py torch"
    ],

    "FAISS": [
        "faiss"
    ],

    "LangChain": [
        "langchain",
        "lang chain"
    ]
}


def normalize_text(text):
    """
    Normalize text for matching.
    """

    text = text.lower()

    text = re.sub(
        r"[^a-zA-Z0-9+#./\-\s]",
        " ",
        text
    )

    text = re.sub(
        r"\s+",
        " ",
        text
    )

    return text.strip()


def skill_exists(resume_text, skill):

    normalized_resume = normalize_text(
        resume_text
    )

    skill_lower = skill.lower()

    variations = SKILL_VARIATIONS.get(
        skill,
        [skill_lower]
    )

    for variation in variations:

        normalized_variation = normalize_text(
            variation
        )

        # Word boundary matching
        pattern = (
            r"(?<![a-zA-Z0-9])"
            + re.escape(normalized_variation)
            + r"(?![a-zA-Z0-9])"
        )

        if re.search(
            pattern,
            normalized_resume
        ):
            return True

    return False


def extract_skills(
    resume_text,
    required_skills
):

    matched = []
    missing = []

    for skill in required_skills:

        if skill_exists(
            resume_text,
            skill
        ):
            matched.append(skill)

        else:
            missing.append(skill)

    total = len(required_skills)

    if total > 0:

        percentage = round(
            (len(matched) / total) * 100,
            1
        )

    else:

        percentage = 0

    return {
        "matched_skills": matched,
        "missing_skills": missing,
        "match_percentage": percentage
    }