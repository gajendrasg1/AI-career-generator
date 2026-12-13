# ✦ CareerCraft AI – Personalized Career Content Generator

### Build Your Career. Discover Your Potential. Shape Your Future.

CareerCraft AI is an AI-powered career guidance application designed to help students plan their professional journeys. It analyzes students' education, skills, interests and career goals to generate personalized career recommendations, skill-gap analysis, learning roadmaps, interview preparation and resume-ready content.

The application features a modern, interactive dashboard that makes career planning simple and accessible.

## 🚀 Key Features

- **AI-Powered Career Guidance:** Generates personalized career recommendations based on student profiles.
- **Professional Summary Generator:** Creates professional summaries tailored to target job roles.
- **Skill Gap Analysis:** Identifies missing skills and recommends areas for improvement.
- **Personalized Learning Roadmap:** Provides structured learning stages and practical resources.
- **Interview Preparation:** Generates role-specific interview questions with answer guidance.
- **Resume Content Generator:** Creates resume-ready professional content.
- **PDF Report Generation:** Downloads personalized career reports in PDF format.
- **Profile Management:** Saves and retrieves previous student profiles using SQLite.
- **Multiple AI Options:** Supports local AI through Ollama and cloud AI through Google Gemini.
- **Modern User Interface:** Attractive dashboard with interactive tabs and gradient-based design.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Streamlit | Frontend and user interface |
| Ollama | Local AI model integration |
| Google Gemini | Cloud AI integration |
| SQLite | Database management |
| ReportLab | PDF generation |
| HTML & CSS | UI styling |

## 🖥️ Application Modules

1. **Overview:** Displays the student's professional summary.
2. **Skill Gap Analysis:** Identifies skills that need improvement.
3. **Learning Roadmap:** Provides a step-by-step learning plan.
4. **Interview Preparation:** Generates interview questions and answer guidance.
5. **Resume Builder:** Generates downloadable resume-ready content.

## 📂 Project Structure

```text
CareerCraft-AI/
│
├── app.py
├── career_engine.py
├── database.py
├── exporters.py
├── requirements.txt
├── README.md
├── SETUP.md
├── .env.example
├── .gitignore
│
└── .streamlit/
    └── config.toml
```

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/gajendrasg1/AI-career-generator.git
```

### 2. Open the Project Folder

```bash
cd AI-career-generator
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure AI

**Option A: Ollama (No API Key Required)**

Install Ollama and download a local model:

```bash
ollama pull llama3.2
```

Open the Ollama application and select Ollama in the CareerCraft AI sidebar.

**Option B: Google Gemini**

Select Gemini in the application sidebar and enter your Gemini API key.

### 7. Run the Application

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal.

## 🎯 Project Objectives

- To provide personalized career guidance to students.
- To identify skill gaps between existing skills and career requirements.
- To generate structured learning paths for career development.
- To improve students' interview preparation.
- To simplify professional summary and resume content generation.
- To make AI-based career planning accessible through a user-friendly interface.

## 🔮 Future Enhancements

- AI-powered resume analysis.
- Job recommendation system.
- LinkedIn profile optimization.
- Career progress tracking.
- Personalized certification recommendations.
- Integration with job portals.
- Interactive AI career chatbot.

## 🔐 Security

- API keys should never be uploaded to GitHub.
- Local AI generation is available through Ollama.
- The `.env` file is excluded using `.gitignore`.
- Student profiles are stored in a local SQLite database.

## 👨‍💻 Developer

**Gajendra S G**

GitHub: [@gajendrasg
