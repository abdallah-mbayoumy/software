# Kinetic — Smart Health & Fitness Tracker (Phase 4 MVC Prototype)

## Quick Start
```bash
pip install -r requirements.txt
python app.py
```
Open `http://127.0.0.1:5000` and log in with:
- **Email:** `demo@kinetic.app`
- **Password:** `Demo1234!`

---

## Team Work Split & Git Branches (4 Members)

| Member | Branch Name | Owned Files |
|---|---|---|
| **Member 1 (Lead)** | `main` | `app.py`, `config.py`, `models.py`, `seed.py`, `templates/base.html`, `static/css/style.css` |
| **Member 2** | `feature/auth` | `routes/auth.py`, `templates/auth/*` |
| **Member 3** | `feature/meals` | `routes/meals.py`, `templates/meals.html` |
| **Member 4** | `feature/workouts` | `routes/workouts.py`, `routes/dashboard.py`, `templates/workouts.html`, `templates/dashboard.html` |

### Git Workflow for Friends
1. `git clone <repo-url>`
2. `git checkout -b feature/<your-part>`
3. Edit only your assigned files, then:
   `git add . && git commit -m "Implement <part>" && git push -u origin feature/<your-part>`
4. Open a Pull Request into `main`.
