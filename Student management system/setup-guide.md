# Setup Guide

Do this **before** writing code, ideally in the first 30 minutes.

## 1. Prerequisites

| Tool | Version | Check |
|---|---|---|
| Python | 3.11+ | `python --version` (or `python3 --version`) |
| Node.js | 20+ (includes npm) | `node --version` |
| Git | any recent | `git --version` |
| VS Code | latest | with the Python and ESLint extensions |
| REST client | any | VS Code "Thunder Client" extension, Postman, or `curl` |
| AI coding tool | your choice | Claude Code, Copilot, Cursor and similar |

## 2. Create the Repository

```bash
mkdir student-management-system && cd student-management-system
git init
mkdir docs backend frontend
```

Copy the kit into it:
- `docs/*.md` from this kit into `docs/`
- `AGENTS.md` into the repo root (your AI tool reads it automatically or you point it there)

Create the root `.gitignore`:

```gitignore
# Python
.venv/
__pycache__/
*.pyc
instance/
.pytest_cache/

# Node
node_modules/
dist/

# Secrets and OS files
.env
.DS_Store
```

Make your first commit: `git add . && git commit -m "chore: add project docs"`.

## 3. Backend Setup

```bash
cd backend
python -m venv .venv
```

Activate the virtual environment:

| OS / shell | Command |
|---|---|
| Windows (PowerShell) | `.venv\Scripts\Activate.ps1` |
| Windows (cmd) | `.venv\Scripts\activate.bat` |
| macOS / Linux | `source .venv/bin/activate` |

You should see `(.venv)` in your prompt. Then:

```bash
pip install flask flask-sqlalchemy flask-jwt-extended flask-cors marshmallow python-dotenv pytest
pip freeze > requirements.txt
```

Create `backend/.env.example` (commit this) and copy it to `.env` (never commit):

```env
FLASK_ENV=development
SECRET_KEY=change-me
JWT_SECRET_KEY=change-me-too
DATABASE_URL=sqlite:///sms.db
CORS_ORIGIN=http://localhost:5173
```

Generate real random values for `SECRET_KEY` and `JWT_SECRET_KEY` in your own `.env`:
`python -c "import secrets; print(secrets.token_hex(32))"`

Run the API (once `run.py` exists):

```bash
python run.py              # http://localhost:5000
python seed.py             # reset DB + demo data
pytest -q                  # tests
```

## 4. Frontend Setup

```bash
cd frontend       # from the repo root; if the folder is empty:
npm create vite@latest . -- --template react
npm install
npm install react-router-dom axios
```

Create `frontend/.env.example` (commit) and `.env` (not committed):

```env
VITE_API_URL=http://localhost:5000/api/v1
```

Run the app:

```bash
npm run dev       # http://localhost:5173
npm run lint
npm run build     # production build check
```

## 5. Walking Skeleton Check (Milestone 0)

You are ready when all of these are true:

- [ ] `GET http://localhost:5000/api/v1/health` returns `{"data":{"status":"ok"}}`
- [ ] The React page at `http://localhost:5173` shows "API OK" using that endpoint
- [ ] No CORS error in the browser console
- [ ] Both servers run at the same time in two terminals
- [ ] First commit pushed to GitHub

## 6. Recommended Terminal Layout

| Terminal | Folder | Command |
|---|---|---|
| 1 | `backend/` (venv active) | `python run.py` |
| 2 | `frontend/` | `npm run dev` |
| 3 | `backend/` (venv active) | `pytest -q`, `python seed.py`, git commands |

## 7. Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `ModuleNotFoundError: flask` | venv not active | Activate the venv, check `(.venv)` in the prompt |
| PowerShell blocks activation script | Execution policy | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or use cmd |
| Browser: "blocked by CORS policy" | CORS origin mismatch or backend not running | `CORS_ORIGIN` must exactly match `http://localhost:5173` (no trailing slash). Restart Flask after editing `.env` |
| `Network Error` in axios | Backend down / wrong `VITE_API_URL` | Check terminal 1, check `.env`, restart `npm run dev` after editing `.env` |
| `401` on every request | Token missing or expired | Check `Authorization` header in the Network tab, log in again |
| `422` on submit | Validation failed | Read `response.error.details` in the Network tab |
| `Address already in use` | Another process on port 5000/5173 | Stop the other process or change the port |
| DB seems stale / has old schema | Models changed, SQLite not migrated | Run `python seed.py` (drops and recreates) |
| `sqlite3.OperationalError: no such table` | `db.create_all()` not run | Make sure the app factory calls it, then restart |
| Vite env variable is `undefined` | Missing `VITE_` prefix or no restart | Variables must start with `VITE_`; restart the dev server |
| Changes not showing | Browser cache / wrong terminal | Hard refresh (Ctrl+Shift+R), confirm the right server is running |

## 8. README Template (the final deliverable)

Your repo `README.md` should include: project description, features list, tech stack, setup and run steps (copy sections 3-4), demo credentials, project structure, how to run tests, screenshots (4+), known limitations, and what you would build next.
