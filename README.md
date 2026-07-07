# Academic Management System

A lightweight, fast, glassmorphism-styled school/academic management system.
FastAPI backend, SQLite (Postgres-ready) database, vanilla JS + htmx-friendly
frontend, full Turkish/Russian/Ukrainian i18n, PDF/Excel report cards, RBAC,
and one-click launch on Windows, Linux, and Oracle Cloud.

## What's included

- **Auth & RBAC**: JWT login, three roles (admin / teacher / student).
- **User, class, course, enrollment management** (admin CRUD).
- **Grading module**: teachers enter scores, weighted average + pass/fail
  status computed automatically.
- **Reports**: PDF and Excel report cards, fully translated headers/footers.
- **Simple scheduling assistant**: greedy conflict-free timetable suggestion.
- **i18n**: `tr` / `ru` / `uk` JSON dictionaries, instant client-side language
  switching with no page reload, persisted per-user.
- **Glassmorphism UI**: minimal login + dashboard screen with a language
  switcher, ready to extend.
- **Docker + docker-compose** for containerized deployment.
- **One-click scripts**: `run.sh` (Linux/macOS), `run.bat` (Windows),
  `deploy_oracle_cloud.sh` (Oracle Cloud / any Ubuntu or RHEL VM).

## Quick start (local, no Docker)

### Linux / macOS
```bash
chmod +x run.sh
./run.sh
```

### Windows
Double-click `run.bat`, or from a terminal:
```bat
run.bat
```

Either script will:
1. Create a Python virtual environment (first run only).
2. Install dependencies.
3. Prompt you to create the first admin account (first run only).
4. Start the server at **http://localhost:8000**.

Open http://localhost:8000 in a browser to see the dashboard.

## Quick start (Docker)

```bash
docker compose up -d --build
docker compose exec app python seed.py admin@example.com yourpassword "Admin Name"
```

Then visit **http://localhost:8000**.

## Deploying to Oracle Cloud (or any Ubuntu/RHEL VM)

1. Copy the project to the server:
   ```bash
   scp -r academic_system your_user@YOUR_SERVER_IP:~/
   ```
2. SSH in and run the deploy script:
   ```bash
   ssh your_user@YOUR_SERVER_IP
   cd academic_system
   chmod +x deploy_oracle_cloud.sh
   ./deploy_oracle_cloud.sh
   ```
   This installs Docker if needed, generates a random JWT secret, opens port
   8000 in `ufw` if present, and starts the container.
3. **Important**: also open TCP port 8000 (or put Nginx/Caddy with TLS in
   front of it) in your Oracle Cloud **Security List / Network Security
   Group** for the VCN — Oracle Cloud firewalls at the cloud level
   independently of the OS firewall.
4. Create the first admin account:
   ```bash
   sudo docker compose exec app python seed.py admin@example.com yourpassword "Admin Name"
   ```

## API docs

Once running, interactive API docs are available at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

## Project layout

```
app/
  main.py              FastAPI app, router wiring, static frontend mount
  core/                config, security (JWT/bcrypt), auth dependencies
  models/              SQLAlchemy ORM models
  schemas/             Pydantic request/response models
  api/                 route handlers (auth, users, classes, grades, reports, scheduling, locales)
  services/             pure business logic (grading math, PDF/Excel export, scheduling)
  locales/             tr.json / ru.json / uk.json translation dictionaries
frontend/              static glassmorphism SPA (login + dashboard)
seed.py                creates the first admin user
run.sh / run.bat       one-click local launchers
deploy_oracle_cloud.sh one-click cloud deploy (Docker-based)
Dockerfile, docker-compose.yml
```

## Switching to PostgreSQL

Change one environment variable — no code changes needed:
```
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/dbname
```
Add `asyncpg` to `requirements.txt` if using Postgres.

## Security notes

- Change `JWT_SECRET` in production (the Oracle Cloud deploy script generates
  a random one automatically into `.env`).
- Passwords are hashed with bcrypt via `passlib`.
- Only an authenticated admin can create teacher/admin accounts or manage
  classes/courses/enrollments; teachers can only enter grades for courses,
  not manage users.
- For real KVKK/GDPR-style compliance you'll want to add: consent logging,
  a "right to erasure" endpoint per user, and encryption at rest (SQLCipher
  for SQLite, or `pgcrypto` for Postgres) if deployed on shared
  infrastructure.
