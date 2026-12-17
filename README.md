# CareerHub — One Platform. Every Career Opportunity.

CareerHub is an AI-powered career development platform combining six integrated products:
1. **Job Portal** (INR `₹` salary formatting, Indian & global roles, application lifecycle tracking)
2. **Learning Management System** (Courses, lessons, quizzes, progress tracking, PDF certificates)
3. **AI Interview Preparation** (Provider-independent LLM mock interviews, rubric scoring, final reports)
4. **AI Resume Builder** (Multi-template ReportLab PDF generation, ATS JD analysis, AI rewriting)
5. **Coding Practice Platform** (Coding challenges, MCQs, leaderboard, safe external sandbox abstraction)
6. **Career Analytics Dashboard** (Personalized Job Seeker dashboard, Recruiter console, Admin console)

---

## Architecture

```
careerhub/
├── android/            # Native Kotlin + Jetpack Compose + Material 3 (:app, :core, :domain, :data, :presentation)
├── backend/            # Django 5.1 + DRF + SimpleJWT + Channels + Celery + PostgreSQL + ReportLab
├── admin-dashboard/    # React + TypeScript + Vite + Tailwind + Recharts Recruiter & Admin Console
├── docker-compose.yml  # Full-stack PostgreSQL + Redis + Django + Celery + Dashboard orchestration
└── .env.example        # Environment configuration template
```

---

## Quick Start (Docker Compose)

```bash
cp .env.example .env
docker compose up --build
```

- **Backend API**: `http://localhost:8000/api/v1/`
- **Swagger / OpenAPI Docs**: `http://localhost:8000/api/docs/`
- **React Recruiter & Admin Dashboard**: `http://localhost:5173`

---

## Local Development Setup

### 1. Backend (Django + PostgreSQL)

```bash
cd backend
python -m venv .venv
# Windows: .venv\Scripts\activate  |  Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
# Set USE_SQLITE=True in .env for quick local dev without PostgreSQL, or configure POSTGRES_* vars
python manage.py migrate
python manage.py seed_careerhub
python manage.py runserver
```

Run backend tests:
```bash
pytest
```

### 2. React Recruiter & Admin Dashboard

```bash
cd admin-dashboard
npm install
npm run dev
```

Build & test:
```bash
npm test
npm run build
```

### 3. Android Application (Kotlin + Jetpack Compose)

Open `android/` in **Android Studio** (Ladybug or newer) with JDK 17 & Android SDK 35:
- Emulator API base URL defaults to `http://10.0.2.2:8000/api/v1/` in `android/data/build.gradle.kts`.
- Build Debug APK: `./gradlew :app:assembleDebug`
- Build Release AAB: `./gradlew :app:bundleRelease`
- Run unit tests: `./gradlew testDebugUnitTest`

---

## Development Demo Credentials

Created automatically by `python manage.py seed_careerhub`:

| Role | Email | Password |
| --- | --- | --- |
| Job Seeker | `seeker@careerhub.in` | `CareerHub@123` |
| Recruiter | `recruiter@careerhub.in` | `CareerHub@123` |
| Administrator | `admin@careerhub.in` | `CareerHub@123` |

---

## AI & Sandbox Configuration

- **AI Provider**: Set `AI_PROVIDER` (`openai_compatible` or `gemini`), `AI_API_KEY`, `AI_API_BASE_URL`, and `AI_MODEL` in `.env`. If `AI_API_KEY` is omitted, the platform runs normally and returns a clear `ai_configured: false` notice.
- **Code Execution Sandbox**: Set `CODE_EXECUTION_PROVIDER=piston` and `CODE_EXECUTION_PROVIDER_URL` in `.env`. User-submitted code is never executed inside the Django server.
