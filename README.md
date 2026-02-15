# Resume Screening & Skill Gap Analysis API

A production-ready FastAPI backend system that leverages NLP and ML to match resumes with job descriptions, identify skill gaps, and predict shortlisting probability.

## 🎯 Features

- **Resume Analysis**: Upload and parse PDF/DOCX resumes, extract skills using NLP
- **Job Matching**: Match resumes to job descriptions with similarity scoring
- **Skill Gap Analysis**: Identify missing skills and provide learning recommendations
- **Shortlist Prediction**: ML-powered probability prediction for candidate shortlisting
- **Authentication**: JWT-based auth with role-based access control (Admin, Recruiter, Student)
- **Production-Ready**: Docker containerization, PostgreSQL database, comprehensive testing

## 📸 Screenshots

### API Documentation (Swagger UI)
![Swagger UI](http://localhost:8000/docs)
*Interactive API documentation available at `/docs`*

### Database Management (pgAdmin)
![pgAdmin Dashboard](http://localhost:5050)
*Visual database management with pgAdmin*

### Architecture Overview
```mermaid
graph TD
    Client["Client / Frontend"] -->|HTTP Requests| API["API Layer (FastAPI)"]
    API -->|Validation| Schemas["Pydantic Schemas"]
    API -->|Business Logic| Services["Service Layer"]
    Services -->|Data Access| Models["SQLAlchemy Models"]
    Services -->|NLP & ML| ML["ML Pipeline"]
    Models -->|Persist| DB[("PostgreSQL Database")]
    ML -->|Extract| Spacy["spaCy NLP"]
    ML -->|Predict| Sklearn["Scikit-learn Models"]
```

## 🏗 Architecture

```
Routes (API Layer) → Services (Business Logic) → ML Module → Database Models
```

**Layered Architecture:**
- **Routes**: Handle HTTP requests/responses
- **Services**: Implement business logic
- **ML Module**: NLP processing and predictions
- **Models**: Database ORM models
- **Schemas**: Request/response validation

## 🛠 Tech Stack

- **Backend**: FastAPI, Python 3.10+
- **Database**: PostgreSQL, SQLAlchemy ORM
- **Authentication**: JWT, bcrypt
- **ML/NLP**: spaCy, scikit-learn, TF-IDF
- **File Processing**: pdfplumber, python-docx
- **Deployment**: Docker, Docker Compose

## 📡 API Endpoints

### Authentication
- `POST /register` - User registration
- `POST /login` - Login and get JWT token

### Resume Management
- `POST /upload-resume` - Upload resume (PDF/DOCX)

### Job Management
- `POST /upload-job` - Create job description

### Matching & Prediction
- `POST /match` - Match resume to job
- `GET /predict-shortlist/{resume_id}/{job_id}` - Predict shortlisting probability

## 🚀 Quick Start

### Using Docker (Recommended)

```bash
# Clone and navigate
cd resume-screening-api

# Copy environment file
cp .env.example .env

# Start services
docker-compose up --build

# API will be available at http://localhost:8000
# API docs at http://localhost:8000/docs
```

### Local Development

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_sm

# Set environment variables
export DATABASE_URL="postgresql://user:password@localhost:5432/resume_db"
export JWT_SECRET_KEY="your-secret-key"

# Run database migrations
alembic upgrade head

# Start server
uvicorn app.main:app --reload --port 8000
```

## 📊 Database Schema

```
User
├── id (PK)
├── email (unique)
├── hashed_password
├── role (admin/recruiter/student)
└── created_at

Resume
├── id (PK)
├── user_id (FK → User)
├── file_path
├── original_text
├── extracted_skills (JSON)
└── created_at

JobDescription
├── id (PK)
├── recruiter_id (FK → User)
├── title
├── description
├── required_skills (JSON)
└── created_at

MatchResult
├── id (PK)
├── resume_id (FK → Resume)
├── job_id (FK → JobDescription)
├── match_score
├── matched_skills (JSON)
├── missing_skills (JSON)
├── recommendations (JSON)
├── shortlist_probability
└── created_at
```

## 🤖 ML Pipeline

### 1. Skill Extraction
- Uses **spaCy** with custom pattern matching
- Maintains curated skill dictionary (programming languages, frameworks, tools)
- Normalizes skill names (e.g., "JS" → "JavaScript")

### 2. Resume-Job Matching
- **TF-IDF vectorization** of resume and job description text
- **Cosine similarity** calculation for match scoring
- Skill intersection/difference analysis

### 3. Shortlist Prediction
- **RandomForest classifier** trained on features:
  - Match score
  - Number of matched/missing skills
  - Resume and job description lengths
- Model saved with `joblib`, loaded at startup
- Outputs probability (0-1) and risk level (Low/Medium/High)

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v
```

## 📖 API Usage Examples

### 1. Register a User

```bash
curl -X POST http://localhost:8000/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "recruiter@example.com",
    "password": "SecurePass123!",
    "role": "recruiter"
  }'
```

### 2. Login

```bash
curl -X POST http://localhost:8000/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "recruiter@example.com",
    "password": "SecurePass123!"
  }'
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

### 3. Upload Resume

```bash
curl -X POST http://localhost:8000/upload-resume \
  -H "Authorization: Bearer <your_token>" \
  -F "file=@resume.pdf"
```

**Response:**
```json
{
  "resume_id": 1,
  "extracted_skills": ["Python", "FastAPI", "PostgreSQL", "Docker", "Machine Learning"]
}
```

### 4. Create Job Description

```bash
curl -X POST http://localhost:8000/upload-job \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Senior Backend Engineer",
    "description": "We are looking for a backend engineer with expertise in Python, FastAPI, PostgreSQL, and microservices architecture."
  }'
```

**Response:**
```json
{
  "job_id": 1,
  "required_skills": ["Python", "FastAPI", "PostgreSQL", "Microservices"]
}
```

### 5. Match Resume to Job

```bash
curl -X POST http://localhost:8000/match \
  -H "Authorization: Bearer <your_token>" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_id": 1,
    "job_id": 1
  }'
```

**Response:**
```json
{
  "match_score": 0.78,
  "matched_skills": ["Python", "FastAPI", "PostgreSQL"],
  "missing_skills": ["Microservices"],
  "recommendations": [
    "Learn microservices architecture patterns",
    "Gain experience with distributed systems"
  ]
}
```

### 6. Predict Shortlisting

```bash
curl -X GET http://localhost:8000/predict-shortlist/1/1 \
  -H "Authorization: Bearer <your_token>"
```

**Response:**
```json
{
  "shortlist_probability": 0.72,
  "risk_level": "High"
}
```

## 🔧 Configuration

Environment variables (`.env`):

```ini
# Database
DATABASE_URL=postgresql://resume_user:resume_pass@db:5432/resume_db

# JWT Authentication
JWT_SECRET_KEY=your-super-secret-key-change-in-production
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# File Upload
MAX_FILE_SIZE_MB=10
ALLOWED_FILE_TYPES=pdf,docx

# ML Models
SPACY_MODEL=en_core_web_sm
```

## 🐳 Docker Services

- **app**: FastAPI application (port 8000)
- **db**: PostgreSQL 15 (port 5432)
- **pgadmin**: Database admin UI (port 5050, optional)

## 📂 Project Structure

```
resume-screening-api/
├── app/
│   ├── main.py              # FastAPI app initialization
│   ├── config.py            # Environment configuration
│   ├── database.py          # Database connection
│   ├── dependencies.py      # Dependency injection
│   │
│   ├── models/              # SQLAlchemy ORM models
│   │   ├── user.py
│   │   ├── resume.py
│   │   ├── job.py
│   │   └── match.py
│   │
│   ├── schemas/             # Pydantic schemas
│   │   ├── auth.py
│   │   ├── resume.py
│   │   ├── job.py
│   │   └── match.py
│   │
│   ├── routes/              # API endpoints
│   │   ├── auth.py
│   │   ├── resume.py
│   │   ├── job.py
│   │   └── match.py
│   │
│   ├── services/            # Business logic
│   │   ├── auth_service.py
│   │   ├── resume_service.py
│   │   ├── job_service.py
│   │   └── match_service.py
│   │
│   ├── ml/                  # ML pipeline
│   │   ├── skill_extractor.py
│   │   ├── text_processor.py
│   │   ├── matcher.py
│   │   ├── predictor.py
│   │   └── models/          # Saved models
│   │
│   └── utils/               # Utilities
│       ├── security.py      # JWT, hashing
│       ├── file_parser.py   # PDF/DOCX parsing
│       └── exceptions.py    # Custom exceptions
│
├── tests/                   # Test suite
├── alembic/                 # Database migrations
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🔐 Security

- **Password Hashing**: bcrypt with salt
- **JWT Tokens**: HS256 algorithm, 30-minute expiry
- **Role-Based Access**: Admin, Recruiter, Student roles
- **Input Validation**: Pydantic schemas for all endpoints
- **File Validation**: Type and size checks for uploads

## 🚀 Future Enhancements

- [ ] Advanced NLP with transformer models (BERT, GPT)
- [ ] Real-time matching with WebSockets
- [ ] Resume ranking across multiple jobs
- [ ] Analytics dashboard for recruiters
- [ ] Resume builder with optimization suggestions
- [ ] ATS (Applicant Tracking System) optimization scoring
- [ ] Batch processing for multiple resumes
- [ ] Email notifications for matches
- [ ] Integration with job boards (LinkedIn, Indeed)
- [ ] Multi-language support

## 📝 License

MIT License

## 🤝 Contributing

Contributions welcome! Please read the contributing guidelines first.

## 📧 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ using FastAPI, spaCy, and scikit-learn**
