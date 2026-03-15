# Resume Analyzer — AI Microservice

A FastAPI-based AI/NLP microservice that analyzes resumes and returns structured JSON results. Designed to integrate with a Spring Boot backend as part of a microservice architecture.

---

## Features

- **Skill Extraction** — keyword matching against a curated skill database + spaCy NLP
- **Experience Level Detection** — rule-based detection (junior / mid / senior)
- **Resume Scoring** — weighted scoring system (0–100)
- **Missing Skill Detection** — identifies gaps for a given target job role
- **Auto-generated API docs** — Swagger UI at `/docs`, ReDoc at `/redoc`

---

## Project Structure

```
ai-service/
├── app/
│   ├── main.py                  # FastAPI app + lifespan (model loading)
│   ├── config/
│   │   └── settings.py          # App settings via Pydantic BaseSettings
│   ├── routes/
│   │   └── resume_routes.py     # API endpoints
│   ├── services/
│   │   ├── resume_analyzer.py   # Analysis pipeline (steps 1–5)
│   │   └── skill_extractor.py   # Skill extraction (keyword + NLP)
│   ├── models/
│   │   ├── request_models.py    # Pydantic request & response models
│   │   └── response_models.py   # Re-exports
│   ├── utils/
│   │   └── text_cleaner.py      # Text normalization utilities
│   └── data/
│       └── skills_database.json # Curated skills by category
├── requirements.txt
├── Dockerfile
└── README.md
```

---

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Run the server

```bash
uvicorn app.main:app --reload
```

### 3. Open API docs

```
http://localhost:8000/docs
```

---

## API Endpoints

### `GET /health`
Returns service status. Used by the backend for health checks.

```json
{
  "status": "AI service running",
  "version": "1.0.0"
}
```

---

### `POST /analyze-resume`

**Request body:**
```json
{
  "resume_text": "Java developer with Spring Boot, SQL, and REST API experience. Built microservices.",
  "target_job_role": "Backend Developer"
}
```

**Response:**
```json
{
  "skills": ["Java", "Microservices", "REST API", "Spring Boot", "SQL"],
  "score": 72,
  "experience_level": "mid",
  "missing_skills": ["Docker", "Git"]
}
```

---

## Resume Scoring Algorithm

| Signal                     | Points      |
|----------------------------|-------------|
| Each detected skill        | +10 (max 50)|
| Projects / work mentioned  | +15         |
| Certifications mentioned   | +15         |
| Education mentioned        | +10         |
| **Maximum possible score** | **100**     |

---

## Experience Level Detection

| Level   | Keywords                                       |
|---------|------------------------------------------------|
| Junior  | intern, student, graduate, fresher, entry level|
| Mid     | developer, engineer, programmer, associate     |
| Senior  | senior, lead, architect, manager, principal    |

Senior takes priority over mid, mid takes priority over junior.

---

## Docker

```bash
# Build image
docker build -t resume-ai-service .

# Run container
docker run -p 8000:8000 resume-ai-service
```

---

## Integration with Spring Boot

The Spring Boot backend should call:

```
POST http://localhost:8000/analyze-resume
Content-Type: application/json

{
  "resume_text": "<extracted resume text>",
  "target_job_role": "Backend Developer"
}
```

---

## Extending the Skill Database

Edit `app/data/skills_database.json` to add more skills per category.
No code changes required — the service reads the file at startup.

---

## Future Improvements

- BERT-based contextual resume understanding
- LLM-powered skill extraction for niche technologies
- ATS (Applicant Tracking System) compatibility scoring
- Job-matching AI with vector similarity
- AI-generated interview question suggestions