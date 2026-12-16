<<<<<<< HEAD

=======
<div align="center">

#  Kinetic — Smart Health & Fitness Tracker

**CSAI 203: Introduction to Software Engineering · Fall 2026 **

[![Python](https://img.shields.io/badge/Python-3.11+-0F172A?style=for-the-badge&logo=python&logoColor=06B6D4)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.0+-0F172A?style=for-the-badge&logo=flask&logoColor=10B981)](https://flask.palletsprojects.com/)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-ORM-0F172A?style=for-the-badge&logo=sqlite&logoColor=06B6D4)](https://www.sqlalchemy.org/)
[![Architecture](https://img.shields.io/badge/Pattern-MVC-10B981?style=for-the-badge)](#mvc-architecture)
[![Phase](https://img.shields.io/badge/Phase_4-Prototype_Complete-06B6D4?style=for-the-badge)](#feature-roadmap)

*A clean, responsive Model–View–Controller (MVC) web application for tracking daily nutrition, calorie budgets, workout sessions, streaks, and fitness goals.*

</div>

---

##  Quick Start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Run the application (auto-creates SQLite DB & seeds sample data)
python app.py
```

Open **`http://127.0.0.1:5000`** in your browser and sign in with the seeded demo account:
- **Email:** `demo@kinetic.app`
- **Password:** `Demo1234!`

---

##  MVC Architecture

```text
kinetic_tracker/
├── app.py                   # Flask app factory, DB init & Blueprint registration
├── config.py                # App configuration & SQLite URI
├── models.py                # [MODEL] 14 SQLAlchemy ORM entities + BMI/calorie logic
├── seed.py                  # Initial food catalog, exercise library & demo user
├── routes/                  # [CONTROLLER] Modular Flask Blueprints
│   ├── auth.py              #   Registration, Login/Logout, Profile & Goals
│   ├── dashboard.py         #   Calorie gauge, workout streak & recent activity
│   ├── meals.py             #   Food search, meal logging & budget alerts
│   ├── workouts.py          #   Multi-exercise workout logging & history
│   ├── community.py         #   Phase 5 placeholder
│   └── admin.py             #   Phase 5 placeholder
├── templates/               # [VIEW] Jinja2 HTML5 templates (Kinetic UI)
└── static/css/style.css     # Responsive Kinetic theme (#0F172A / #06B6D4 / #10B981)
```

---

## ✅ Feature Roadmap

### Phase 4 — Core Functionality Prototype (Completed)
- [x] **Authentication & Profile (`FR-01` – `FR-04`):** Registration, login/logout, profile biometrics with live BMI recalculation, and daily/weekly fitness goals.
- [x] **Meals & Nutrition (`FR-09` – `FR-12`):** Food catalog search, meal logging (`Breakfast`, `Lunch`, `Dinner`, `Snack`), gram-based calorie calculation, item deletion, and excess-calorie alert banner.
- [x] **Workouts & Dashboard (`FR-05`, `FR-08`, `FR-13`, `FR-14`, `FR-16`):** Multi-exercise session logging (sets, reps, weight), total volume calculation, workout streak engine, and daily calorie budget gauge.

### Phase 5 — Final Delivery (Scheduled)
- [ ] **Progress Trend Charts (`FR-15`):** Interactive 7/30/90-day weight & calorie charts.
- [ ] **Community Routine Hub (`FR-17` – `FR-19`):** Create, publish, browse, clone, and rate (1–5★) workout routines.
- [ ] **Admin Console (`FR-20`):** Moderation queue (`Hide` / `Delete` / `Dismiss`) and food/exercise catalog CRUD.

---

##Workload & Branch Split

| Member | GitHub | Branch | Responsibilities & SRS Mapping |
|---|---|---|---|
| **Abdallah Bayoumy** *(Lead)* | `@abdallah-mbayoumy` | `master` · `feature/core-docs` | Core MVC skeleton (`app.py`, `models.py`, `seed.py`), base Kinetic UI, model methods (**FR-03, FR-08, FR-09, FR-10**), and SRS/Design/Phase 4 docs |
| **Nader** | `@s-naderhamed-coder` | `feature/auth-profile` | **FR-01 to FR-04:** User registration, authentication, profile/BMI updates, and goal configuration |
| **Nour** | `@Mr-Light95` | `feature/meals-nutrition` | **FR-09 to FR-12:** Food catalog search, meal logging, calorie tally, and budget exceeded alerts |
| **Omar Amr** | `@Omar-Alghannam` | `feature/workouts-dashboard` | **FR-05, FR-08, FR-13, FR-14, FR-16:** Workout logging, volume calculation, streak tracking, and dashboard |

---

## 📄 Project Documentation
- `CSAI203_SRS_Team05_202402386.pdf` — Phase 2 Software Requirements Specification (SRS)
- `CSAI203_Design_Document_202402386.pdf` — Phase 3 Software Design Document (SDD)
- `CSAI203_Phase4_Report_202402386.pdf` — Phase 4 Prototype & FR Traceability Report
>>>>>>> master
