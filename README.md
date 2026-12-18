# Kinetic — Smart Health & Fitness Tracker (CSAI 203 — Team 05)

A full-stack **Python / Flask MVC** web application for tracking workouts, nutrition, calories, hydration, body measurements, progress charts, custom routines, community sharing, and administrative content moderation.

Built for **CSAI 203 — Introduction to Software Engineering (Fall 2026)**, Zewail City of Science, Technology and Innovation.

---

## Team Members (Team 05)

| Name | University ID | GitHub | Dedicated Branches |
| :--- | :--- | :--- | :--- |
| **Abdallah Bayoumy** *(Rep / Lead)* | `202402386` | `@abdallah-mbayoumy` | `feature/core-docs`, `bonus/repository-coverage` |
| **Omar Amr** | `202402302` | `@Omar-Alghannam` | `feature/workouts-dashboard`, `feature/admin-docker-ci`, `bonus/factory-patterns-fr21-22` |
| **Nour Desouky** | `202401249` | `@Mr-Light95` | `feature/meals-nutrition`, `bonus/hydration-measurements` |
| **Nader Hamed** | `202400453` | `@s-naderhamed-coder` | `feature/auth-profile`, `bonus/achievements-v2-docs` |

---

## Key Features & Architecture
- **100% Baseline SRS (`FR-01`–`FR-20`):** Strong-password registration, 5-attempt/15-min login lockout, profile & auto-BMI, calorie/workout goals, workout logging/editing/filtering/pagination, exercise & food catalog search, meal logging/inline editing & budget-exceeded alerts, daily/weekly summaries, workout streaks, 7/30/90-day Chart.js progress trends, custom routines & Community Hub (search, deep-clone, 1–5★ rating upsert, report), and RBAC Admin Console (moderation queue + `AuditLog` + catalog CRUD).
- **Bonus 1 — Architecture & Design Patterns:**
  - **1A:** 10 modular Flask Blueprints (`routes/`)
  - **1B:** Application Factory `create_app(config_name)` (`config.py`, `app.py`) supporting `development`, `testing`, and `production`
  - **1C:** Repository Pattern (`repositories/`: `Base`, `User`, `Workout`, `Meal`, `Routine`, `Wellness`)
  - **1D:** Strategy Pattern (`patterns/strategies.py`: Mifflin-St Jeor & Harris-Benedict) and Adapter Pattern (`patterns/adapters.py`: CSV & JSON export)
- **Bonus 2 — Requirements Evolution (`FR-21`–`FR-25`, 25 total FRs):** Smart BMR/TDEE Calculator (`FR-21`), CSV/JSON Data Export (`FR-22`), Daily Water Intake Tracker (`FR-23`), Personal Records & Achievement Badges (`FR-24`), and Body Measurements Log (`FR-25`).
- **Bonus 3 — Testing & CI/CD:** 32 automated `pytest` unit & integration tests (`tests/`) with **92.17% statement coverage** across `routes/` and `repositories/`, enforced via GitHub Actions (`.github/workflows/ci.yml`) alongside automated Docker image verification.

---

## Setup & Running

### 1. Run Locally (Python 3.11+)
```bash
git clone https://github.com/abdallah-mbayoumy/software.git
cd software
pip install -r requirements.txt
python app.py
```
Open **http://127.0.0.1:5000** and log in with:
- **Demo User:** `demo@kinetic.app` / `Demo1234!`
- **Admin:** `admin@kinetic.app` / `Admin1234!`

*(Optional: copy `.env.example` to `.env` to customize `SECRET_KEY`, `DATABASE_URL`, or `PORT`.)*

### 2. Run with Docker
```bash
docker build -t kinetic-tracker .
docker run -p 5000:5000 --env-file .env.example kinetic-tracker
```

### 3. Run Automated Tests & Coverage
```bash
python -m pytest -v --cov=routes --cov=repositories --cov-report=term-missing --cov-fail-under=80
```

---

## Project Documentation
- **SRS v1.0:** [CSAI203_SRS_Team05_202402386.pdf](CSAI203_SRS_Team05_202402386.pdf)
- **System Design Document v1.0:** [CSAI203_Design_Document_202402386.pdf](CSAI203_Design_Document_202402386.pdf)
- **Phase 4 Prototype Report:** [CSAI203_Phase4_Report_202402386.pdf](CSAI203_Phase4_Report_202402386.pdf)
- **Phase 5 Final Report:** [CSAI203_FinalReport_Team05_202402386.pdf](CSAI203_FinalReport_Team05_202402386.pdf)
- **SRS v2.0 (Bonus):** [CSAI203_SRS_v2_Team05_202402386.pdf](CSAI203_SRS_v2_Team05_202402386.pdf)
- **Design Document v2.0 (Bonus):** [CSAI203_Design_v2_Team05_202402386.pdf](CSAI203_Design_v2_Team05_202402386.pdf)
- **Bonus Submission Report:** [CSAI203_BonusReport_Team05_202402386.pdf](CSAI203_BonusReport_Team05_202402386.pdf)
