# 🤖 AI Resume Skill Analyzer

An intelligent, high-performance Applicant Tracking System (ATS) resume analyzer and skill-gap assessment application. Built with **Python**, **Streamlit**, **PyMuPDF**, and **NVIDIA NIM AI (Llama 3.1 8B)**.

---

## 📌 Project Overview

The **AI Resume Skill Analyzer** bridges the gap between job seekers and tech recruiters by analyzing resumes against target job descriptions. It extracts technical skills, identifies missing skill requirements, calculates match percentages, and provides actionable recommendations to enhance resume impact.

---

## ✨ Key Features

- **📄 PDF Resume Parsing**: Automatically extracts clean, readable text from uploaded PDF resumes using PyMuPDF (`fitz`).
- **💼 Predefined Job Roles & Custom JDs**: Includes a built-in dropdown selector loaded dynamically from `data/job_skills.json` (Python Developer, ML Engineer, Full Stack, DevOps, AI Engineer, etc.) with automatic Job Description generation.
- **⚡ High-Speed AI Resume Evaluation**: Powered by NVIDIA NIM (`meta/llama-3.1-8b-instruct`), delivering concise, high-precision ATS evaluations in **2–4 seconds**.
- **🛡️ Fail-Safe Fallback System**: Features an instant local deterministic analyzer (`utils/skill_extractor.py`) that returns analysis results in **< 0.1s** if API limits or network timeouts occur.
- **📊 Comprehensive Skill Analysis Dashboard**:
  - **Overall Match Score**: Visual progress bar and percentage score.
  - **Existing Skills**: Categorized evidence levels (Strong, Moderate, Weak) and exact resume citations.
  - **Missing Skills**: Priority ranking (High, Medium, Low) with rationale and action plans.
  - **Resume Improvements**: Section-by-section recommendations to fix bullet points and phrasing.
  - **Recommended Projects**: Portfolio projects suggested specifically to cover identified skill gaps.

---

## 📁 Project Architecture & Structure

```
skill analyzer/
│
├── app.py                      # Main Streamlit UI and dashboard app
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables (NVIDIA_API_KEY)
├── README.md                   # Project documentation
│
├── data/
│   └── job_skills.json         # Job roles database with required skills & aliases
│
└── utils/
    ├── pdf_parser.py           # Extracts raw text from PDF resume uploads
    ├── skill_extractor.py      # Rule-based skill variation matching engine
    └── ai_analyzer.py          # NVIDIA NIM LLM integration, prompt engineering & local fallback
```

---

## 🧩 Component Breakdown

### 1. `app.py`
The frontend interface built with Streamlit. Manages file uploads, dropdown selections, input state updates, interactive dataframes, metric cards, and overall progress layout.

### 2. `utils/ai_analyzer.py`
Connects to NVIDIA NIM API using the `openai` Python SDK. Generates structured JSON responses evaluating candidate experience. Features a 20-second request timeout, model failover list, and a local rule-based fallback mechanism (`generate_local_fallback_analysis`).

### 3. `utils/skill_extractor.py`
Provides normalized keyword matching with alias support (e.g. `sklearn` -> `Scikit-learn`, `aws` -> `AWS`, `ts` -> `TypeScript`) and calculates percentage match metrics.

### 4. `utils/pdf_parser.py`
Reads raw byte streams from uploaded PDF resumes and returns clean text per page using PyMuPDF.

### 5. `data/job_skills.json`
A JSON database containing tech job roles (Python Developer, Data Scientist, Generative AI Engineer, etc.) alongside required skill sets and search aliases.

---

## 🚀 Setup & Installation

### Prerequisites
- Python 3.9+
- NVIDIA API Key (obtain from [NVIDIA Build](https://build.nvidia.com/))

### 1. Clone or Open Project
```bash
cd "skill analyzer"
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
Create or update the `.env` file in the root directory:
```env
NVIDIA_API_KEY=your_nvidia_api_key_here
```

### 4. Run the Application
```bash
streamlit run app.py
```

The web UI will open automatically in your browser at `http://localhost:8501`.

---

## 💡 How to Use

1. **Upload Resume**: Select your text-based resume in `.pdf` format.
2. **Select Job Role or Enter JD**: Choose a predefined role from the dropdown menu (e.g. *Generative AI Engineer*) to auto-fill a standard Job Description, or paste a custom description.
3. **Run Analysis**: Click **🚀 Analyze My Resume**.
4. **Review Results**: View your overall match score, skill breakdown, missing skill priorities, resume revision suggestions, and recommended projects.

---

## ⚙️ Tech Stack

- **Language**: Python
- **Frontend Framework**: Streamlit
- **AI Model**: NVIDIA NIM (`meta/llama-3.1-8b-instruct`)
- **PDF Parser**: PyMuPDF (`fitz`)
- **Data Manipulation**: Pandas
