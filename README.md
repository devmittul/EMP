# Examination Management Portal (EMP)

Examination Management Portal (EMP) is a full-stack web application designed to simplify and automate examination workflows in educational institutions. It provides role-based portals for **Admins**, **Examiners**, and **Students** to manage courses, examinations, rubric criteria, time slots, bookings, evaluations, result publication, and automated reporting.

---

## Table of Contents

- [Features](#features)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Database Schema](#database-schema)
- [Caching & Background Tasks](#caching--background-tasks)
- [Prerequisites](#prerequisites)
- [Configuration](#configuration)
- [Running Locally](#running-locally)
- [API Endpoints](#api-endpoints)
- [Frontend Routes](#frontend-routes)

---

## Features

### Admin Portal
- **Dashboard Analytics**: View live counts of courses, examinations, examiners, students, slots, and bookings.
- **Course Management**: Create, edit, list, and delete courses (deletion is blocked if examinations are linked).
- **Examination Lifecycle Management**:
  - Create and update examinations with duration, maximum marks, assigned active examiner, instructions, and non-overlapping slot creation / student booking windows.
  - Toggle **Slot Creation** (`slot_creation_open`) and **Student Booking** (`booking_open`) windows.
  - Publish results (`results_published`) once an examination is marked **Completed**.
  - Search examinations by name or ID.
- **Rubric Management**: Define evaluation criteria (`criterion_name`, `max_marks`, `weightage`, `description`) per examination, enforcing that total rubric marks do not exceed the examination's maximum marks.
- **Examiner Onboarding & Status**: Create examiner accounts with an auto-generated temporary password delivered via email (rolled back automatically if email delivery fails), and activate or deactivate examiner accounts.
- **Bookings, Slots & History**: Monitor all slots and bookings, inspect registered students per examination, reschedule student bookings to another eligible slot within the same examination, and review completed examination history.

### Examiner Portal
- **First-Login Password Enforcement**: Newly created examiners have `must_change_password = True` and are redirected to `/change-password` until they update their temporary password.
- **Dashboard**: View assigned examinations, upcoming slots, and pending/completed evaluation progress.
- **Slot Management**: Create, update, and delete examination slots (within the admin-enabled slot creation window and after the student booking end time).
- **Student Evaluation**: View booked students and submit rubric-by-rubric marks plus examiner remarks for each eligible booking.
- **Examination Completion**: Mark an assigned examination as **Completed** once the booking window has ended and all active bookings have been evaluated.

### Student Portal
- **Authentication & Profile**: Self-registration, JWT login, and profile/password updates.
- **Dashboard & Upcoming Schedule**: View summary statistics and upcoming booked examinations, plus trigger and download asynchronous examination history CSV exports.
- **Available Examinations & Slot Booking**: Browse examinations open/visible to students, filter by course or search query, inspect available slots, and book seats (one active booking per examination; enforces capacity and booking deadlines).
- **My Bookings & History**: View active bookings, cancel bookings before the booking deadline (automatically restoring slot availability), and inspect full booking history.
- **Results & Feedback**: View published examination scores, examiner remarks, and detailed per-rubric mark breakdowns.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Backend API** | Python, Flask (`3.1.3`), Flask-JWT-Extended (`4.7.4`), Flask-SQLAlchemy (`3.1.1`), Flask-CORS (`6.0.5`), Flask-Mail (`0.10.0`), python-dotenv (`1.2.4`) |
| **Database** | SQLite (`backend/instance/examination.db`, configurable via `DATABASE_URL`) via SQLAlchemy (`2.1.9`) |
| **Frontend SPA** | Vue 3 (`^3.5.42`), Vue Router (`^5.3.1`), Vite (`^8.2.2`), custom CSS design system (`tokens.css`, `base.css`, `components.css`) |
| **Async Tasks & Scheduling** | Celery (`5.7.0`) with `celery[redis]` |
| **Cache & Message Broker** | Redis (`redis` `8.2.0` — DB `0`: Celery broker, DB `1`: Celery result backend, DB `2`: Flask API JSON cache) |

---

## Project Structure

```text
examination-management-portal-v2/
├── README.md
├── backend/
│   ├── .env.example            # Environment variable template (copy to .env)
│   ├── app.py                  # Flask application, JWT auth, RBAC & all REST API endpoints
│   ├── cache.py                # Redis JSON caching helpers & pattern invalidation
│   ├── celery_app.py           # Celery configuration & Celery Beat schedules
│   ├── config.py               # Environment-backed Flask, JWT, CORS, SMTP, Redis & Celery config
│   ├── models.py               # SQLAlchemy ORM models
│   ├── requirements.txt        # Pinned Python dependencies
│   ├── tasks.py                # Celery tasks (daily reminders, monthly report, CSV export)
│   └── instance/
│       ├── examination.db      # SQLite database (auto-created on startup)
│       └── exports/            # Generated student CSV exports (auto-cleaned after 24h)
└── frontend/
    ├── index.html
    ├── package.json
    ├── vite.config.js
    └── src/
        ├── App.vue
        ├── main.js
        ├── assets/
        │   └── styles/         # Ink Teal design tokens, base styles & shared component styles
        ├── config/
        │   └── navigation.js   # Role-based portal sidebar navigation config
        ├── router/
        │   └── index.js        # Route definitions & role/password-change navigation guards
        ├── stores/
        │   └── auth.js         # Reactive JWT token & user state backed by localStorage
        ├── components/
        │   ├── admin/          # Legacy admin components (AdminSidebar, StatCard)
        │   ├── common/         # AlertBanner, AppFooter, AppNavbar, DataCard, EmptyState,
        │   │                   # LoadingState, PageHeader, StatCard, StatusBadge
        │   └── layout/         # PortalLayout (responsive role-aware shell)
        └── views/
            ├── HomeView.vue
            ├── auth/           # LoginView, RegisterView, UnauthorizedView
            ├── admin/          # AdminDashboard, CourseManagement, ExaminationManagement,
            │                   # RubricManagement, ExaminerManagement, RegisteredStudents,
            │                   # BookingManagement, SlotManagement, HistoryManagement
            ├── examiner/       # ExaminerDashboard, ExaminerSlotManagement, BookedStudents,
            │                   # StudentEvaluation, ChangePassword
            └── student/        # StudentDashboard, AvailableExaminations, MyBookings,
                                # ExaminationHistory, ResultsFeedback, Profile
```

---

## Database Schema

Defined in [`backend/models.py`](backend/models.py):

- **`User`** (`users`): Stores `admin`, `examiner`, and `student` accounts (`id`, `name`, `email`, `password_hash`, `role`).
- **`ExaminerProfile`** (`examiner_profiles`): Extended profile for examiners (`examiner_id`, `name`, `contact_details`, `department`, `status`, `must_change_password`).
- **`Course`** (`courses`): Academic courses (`id`, `course_code`, `course_name`, `description`, `status`).
- **`Examination`** (`examinations`): Exam definitions linked to a `Course` and an assigned examiner (`examination_name`, `examination_type`, `duration`, `maximum_marks`, `slot_creation_start/end`, `slot_booking_start/end`, `slot_creation_open`, `booking_open`, `results_published`, `status`, `instructions`).
- **`ExaminationRubric`** (`examination_rubrics`): Per-exam grading criteria (`criterion_name`, `max_marks`, `weightage`, `description`).
- **`ExaminationSlot`** (`examination_slots`): Scheduled time slots for an examination (`date`, `start_time`, `end_time`, `max_student_capacity`, `available_seats`, `status`, `meeting_link`).
- **`Booking`** (`bookings`): Student reservations for a slot (`student_id`, `slot_id`, `booking_date`, `status`).
- **`Evaluation`** (`evaluations`): Completed evaluation record for a booking (`booking_id`, `student_id`, `examiner_id`, `total_marks`, `remarks`, `evaluation_date`, `status`).
- **`EvaluationRubricMark`** (`evaluation_rubric_marks`): Individual rubric scores belonging to an `Evaluation`.

---

## Caching & Background Tasks

### Redis API Caching (`backend/cache.py` & `backend/config.py`)
API responses are cached as JSON in Redis (default `CACHE_REDIS_URL = "redis://localhost:6379/2"`, key prefix `CACHE_KEY_PREFIX = "emp:v1"`) and invalidated automatically on mutations:
- Admin examinations list: `300s` (`CACHE_TTL_ADMIN_EXAMINATIONS`)
- Student examinations list: `300s` (`CACHE_TTL_STUDENT_EXAMINATIONS`)
- Student examination slots: `120s` (`CACHE_TTL_STUDENT_SLOTS`)
- Admin rubrics list: `600s` (`CACHE_TTL_ADMIN_RUBRICS`)

### Celery Tasks & Beat Schedule (`backend/celery_app.py` & `backend/tasks.py`)
Configured via `APP_TIMEZONE` (default `Asia/Kolkata`):
- **`tasks.send_daily_exam_reminders`** *(Beat: daily at 08:00 in `APP_TIMEZONE`)* — Emails students a summary of their upcoming booked examinations.
- **`tasks.generate_monthly_exam_report`** *(Beat: 1st of every month at 08:00 in `APP_TIMEZONE`)* — Compiles examination, evaluation, booking, and top-examiner statistics for the previous month and emails an HTML report to the admin.
- **`tasks.generate_student_csv_export`** *(On-demand via `POST /api/student/export`)* — Exports the student's booking and published result history into `backend/instance/exports/`, removes export files older than 24 hours, and emails a ready notification to the student.

---

## Prerequisites

- **Python** 3.10+ (uses `zoneinfo` from the standard library)
- **Node.js** `^22.18.0 || >=24.12.0` (per [`frontend/package.json`](frontend/package.json))
- **Redis** server running locally on port `6379`
- **SMTP credentials** (e.g., Gmail App Password) for examiner onboarding emails, reminders, monthly reports, and CSV export notifications

---

## Configuration

Backend settings are loaded from environment variables (and automatically from `backend/.env` via [`backend/config.py`](backend/config.py), without overriding OS environment variables).

Copy [`backend/.env.example`](backend/.env.example) to `backend/.env` and update the values for your environment:

- **Required**:
  - `JWT_SECRET_KEY`: Signing secret for JWT tokens (the backend will fail on startup if unset).
- **Server, Database & CORS**:
  - `FLASK_HOST`, `FLASK_PORT`, `FLASK_DEBUG`: Server bind host/port and debug flag (defaults: `127.0.0.1`, `5000`, `false`; `.env.example` sets `FLASK_HOST=0.0.0.0` for deployment).
  - `FLASK_SECRET_KEY`: Flask session secret (falls back to `JWT_SECRET_KEY` if omitted).
  - `DATABASE_URL`: SQLAlchemy database URI (default: `sqlite:///examination.db`).
  - `CORS_ORIGINS`: Comma-separated allowed frontend origins (defaults to `http://localhost:5173,http://127.0.0.1:5173` when unset; set this explicitly for local dev if copying `.env.example`).
- **Initial Admin Seed** *(optional)*:
  - `ADMIN_NAME` (default: `admin`), `ADMIN_EMAIL`, `ADMIN_PASSWORD`: On startup, if no `admin` user exists in the database and both `ADMIN_EMAIL` and `ADMIN_PASSWORD` are set, [`backend/app.py`](backend/app.py) creates the initial admin account. If unset, admin seeding is skipped with a warning log.
- **SMTP Mail**:
  - `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS`, `MAIL_USE_SSL`, `MAIL_USERNAME`, `MAIL_PASSWORD`, `MAIL_DEFAULT_SENDER`: SMTP credentials for examiner onboarding, reminders, monthly reports, and CSV export emails.
- **Redis & Celery**:
  - `CACHE_REDIS_URL`, `CACHE_DEFAULT_TIMEOUT`, `CACHE_TTL_*`, `CACHE_KEY_PREFIX`: API caching settings.
  - `CELERY_BROKER_URL`, `CELERY_RESULT_BACKEND`, `APP_TIMEZONE`: Celery broker/backend URLs and scheduler timezone (default: `Asia/Kolkata`).

---

## Running Locally

### 1. Start Redis
Ensure Redis is running on `localhost:6379`:
```bash
redis-server
```

### 2. Configure and run the Backend (Flask)
```bash
cd backend
cp .env.example .env
# Edit .env: set JWT_SECRET_KEY, ADMIN_EMAIL, ADMIN_PASSWORD, MAIL_*,
# and set CORS_ORIGINS=http://localhost:5173,http://127.0.0.1:5173 for local Vite dev
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```
The Flask API runs on `http://127.0.0.1:5000` (with `FLASK_HOST=127.0.0.1` and `FLASK_PORT=5000`).

### 3. Start Celery Worker & Celery Beat (in separate terminals)
From the `backend/` directory with the virtual environment activated:
```bash
# Terminal A: Celery worker (handles CSV exports & scheduled tasks)
celery -A celery_app.celery_app worker --loglevel=info

# Terminal B: Celery Beat scheduler (triggers daily reminders & monthly reports)
celery -A celery_app.celery_app beat --loglevel=info
```

### 4. Set up and run the Frontend (Vue + Vite)
```bash
cd frontend
npm install
npm run dev
```
The Vite dev server runs on `http://localhost:5173` (ensure `CORS_ORIGINS` in `backend/.env` allows `http://localhost:5173` and `http://127.0.0.1:5173`).

To build the frontend for production:
```bash
cd frontend
npm run build
```

---

## API Endpoints

All protected endpoints require an `Authorization: Bearer <access_token>` header.

### Authentication & Profile
- `POST /api/register` — Register a new student account
- `POST /api/login` — Authenticate user and issue JWT
- `GET /api/profile` — Get current user profile
- `PUT /api/profile` — Update current user's name and email
- `PUT /api/profile/password` — Change current user's password

### Admin (`/api/admin/*`)
- `GET /api/admin/dashboard` — Portal-wide summary statistics
- `GET | POST /api/admin/courses`, `PUT | DELETE /api/admin/courses/<course_id>` — Course management
- `GET | POST /api/admin/examinations`, `PUT | DELETE /api/admin/examinations/<exam_id>` — Examination management
- `PUT /api/admin/examinations/<exam_id>/slot-creation` — Open/close examiner slot creation
- `PUT /api/admin/examinations/<exam_id>/booking` — Open/close student booking
- `PUT /api/admin/examinations/<exam_id>/publish-results` — Publish results for completed examinations
- `GET | POST /api/admin/rubrics`, `PUT | DELETE /api/admin/rubrics/<rubric_id>` — Rubric management
- `GET | POST /api/admin/examiners` — List or create examiners (emails temporary password)
- `PUT /api/admin/examiners/<examiner_id>/activate` | `.../deactivate` — Toggle examiner account status
- `GET /api/admin/registered-students` — View students registered per examination
- `GET /api/admin/bookings` — List bookings with filters
- `PUT /api/admin/bookings/<booking_id>/reschedule` — Reschedule a booking to another slot
- `GET /api/admin/slots` — View all slots
- `GET /api/admin/history` — View completed examination history

### Examiner (`/api/examiner/*`)
- `POST /api/examiner/change-password` — Change temporary password on first login
- `GET /api/examiner/dashboard` — Examiner overview, assigned exams, and evaluation stats
- `POST /api/examiner/examinations/<exam_id>/slots` — Create an examination slot
- `PUT | DELETE /api/examiner/slots/<slot_id>` — Update or delete an examination slot
- `GET /api/examiner/bookings` — List booked students for assigned slots
- `GET | POST /api/examiner/bookings/<booking_id>/evaluate` — Fetch rubrics or submit evaluation marks & remarks
- `PUT /api/examiner/examinations/<exam_id>/complete` — Mark examination as completed

### Student (`/api/student/*`)
- `GET /api/student/dashboard` — Student stats and upcoming examinations
- `GET /api/student/examinations` — List visible examinations (supports `search` and `course_id`)
- `GET /api/student/examinations/<exam_id>/slots` — List slots for an examination
- `POST /api/student/slots/<slot_id>/book` — Book an examination slot
- `GET /api/student/bookings` — List student's bookings
- `PUT /api/student/bookings/<booking_id>/cancel` — Cancel an eligible booking
- `GET /api/student/results` — View published results and rubric feedback
- `POST /api/student/export` — Queue asynchronous CSV export task
- `GET /api/student/export/<task_id>` — Poll CSV export task status
- `GET /api/student/export/<task_id>/download` — Download generated CSV export

---

## Frontend Routes

| Role | Routes |
| :--- | :--- |
| **Public** | `/`, `/login`, `/register`, `/unauthorized` |
| **Admin** | `/admin/dashboard`, `/admin/courses`, `/admin/examinations`, `/admin/rubrics`, `/admin/examiners`, `/admin/registered-students`, `/admin/bookings`, `/admin/slots`, `/admin/history` |
| **Examiner** | `/examiner/dashboard`, `/examiner/slots`, `/examiner/booked-students`, `/examiner/evaluate/:booking_id`, `/change-password` |
| **Student** | `/student/dashboard`, `/student/examinations`, `/student/bookings`, `/student/history`, `/student/results`, `/student/profile` |
