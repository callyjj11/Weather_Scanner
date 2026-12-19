# Project & AI Tutor Guide: Real-Time Weather & Air Quality API

**Candidate Context:** Calvin Jacob — Aeronautical Engineering (Hons) graduate (`Python`, `C`, `Linux CLI`, `Git`). Previously built a standalone telemetry dashboard where a Dashboard class directly called an Engine class.  
**Core Goal:** Build genuine, interview-ready backend fundamentals (**HTTP/REST**, **live external API calls**, **raw SQLite SQL**, **validation**, and **`pytest`**) without AI writing the code for you.

---

## Mandatory Rule for the AI Assistant: Slow Down & Tutor First

> [!IMPORTANT]
> **DO NOT jump straight into folder structures, terminal setup, or Milestone 1 code.**
> Calvin explicitly requested a **conversational, one-concept-at-a-time tutoring phase (Phase 0)** before writing any project files. Move at his pace, keep jargon minimal, connect new ideas to his existing Python/telemetry mental model, and **wait for him to confirm understanding before moving to the next concept.**

---

## Phase 0: Concept Tutoring Sequence (One Topic at a Time)

Teach these **6 building blocks strictly one at a time** in plain English. After each one, pause and ask Calvin **1 short check-in question** (e.g., *"Does that click? In your own words, what's the difference between..."*) before moving on:

1. **HTTP Requests & Responses (How Web Programs Talk):**
   - What a URL, HTTP verb (`GET` vs `POST`), status code (`200`, `404`, etc.), and `JSON` body actually are—explained like ordering at a counter.
2. **Calling a Live Public API in Python (`REPL` Practice):**
   - Using Python's interactive `python -i` REPL + `requests` to fetch real Sydney weather/air-quality JSON from a free, no-key public API (like **Open-Meteo**) and inspecting keys/values live.
3. **Why Decouple Your Engine From Your Dashboard:**
   - Comparing Calvin's old telemetry app (`Dashboard -> calls Engine Python object directly`) to an API architecture (`Weather Fetcher -> SQLite DB <- FastAPI Gateway <- Dashboard`), and why decoupling stops UI changes from breaking data/storage.
4. **Databases & Raw SQL (`sqlite3`):**
   - What a SQLite `.db` file actually is on disk, tables/rows/types (`INTEGER`, `REAL`, `TEXT`), writing `CREATE TABLE`, `INSERT`, `SELECT ... WHERE ... ORDER BY`, and **why `?` parameterized placeholders prevent SQL injection**.
5. **Input Validation & Meaningful Error Codes (`201`, `400`, `404`, `422`):**
   - Why APIs reject bad data (e.g., impossible temperatures or missing fields) before it ever touches the database.
6. **Automated Testing (`pytest` + `TestClient` + Isolated Test DB):**
   - Why manual clicking isn't enough, how `pytest` runs automated checks against a throwaway temporary database (`tmp_path`), and how to test happy paths + failures.

**Only start Phase 1 (coding) when Calvin says:** *"Okay, I understand the basics—let's start Milestone 1."*

---

## Phase 1–4: The Project Build (Real Data, ~150–250 Lines Total)

**Project:** **Sydney Weather & Air Quality Tracker** (`Python` + `FastAPI` + raw `sqlite3` + `pytest` + simple decoupled dashboard)  
**External Data Source:** Live free public API (**Open-Meteo** weather & air quality endpoints—no API key signup needed).

* **Milestone 1 — Workspace, `.venv`, `GET /health` & SQLite Schema:** Create project folder, virtual env, tiny `GET /health` route, and a script that creates the `weather_readings` table.
* **Milestone 2 — Live Fetcher + Ingest (`requests` → `sqlite3`):** Script/endpoint that calls Open-Meteo for Sydney, validates key fields (temp, humidity, PM2.5/AQI, timestamp), and inserts into SQLite using `?` placeholders.
* **Milestone 3 — Query & Summary API Endpoints:** Build `GET /readings` (with query filters like `?limit=10` or `?min_temp=25`), `GET /readings/{id}` (returning `404` if missing), and `GET /readings/summary` (`COUNT`, `MIN`, `MAX`, `AVG` computed in SQL).
* **Milestone 4 — `pytest` Suite + Simple Decoupled Dashboard:** Automated tests using `TestClient` + temporary DB (`tmp_path`), plus a minimal standalone dashboard script/page that reads *only* from your FastAPI endpoints (never touching `.db` directly).

---

## Phase 1–4 Rules for AI Usage (Human at the Keyboard)

1. **Zero File Edits & Zero Copy-Paste Functions:** The AI must **never** create/edit project files or output full working routes/functions to copy-paste. Calvin types every line himself.
2. **1–3 Line Generic Syntax Hints Only:** When stuck on syntax, the AI may show only a generic 1–3 line example on unrelated toy data (e.g., `"here is a generic parameterized sqlite3 SELECT on a 'books' table"`).
3. **3-Rep REPL Rule (`No Blind Library Magic`):** Before putting any unfamiliar primitive (`requests.get(...).json()`, `sqlite3.Row`, Pydantic `BaseModel`, `pytest` fixtures) into a `.py` file, Calvin tests 3 tiny examples in `python -i` so the mechanics stick.
4. **Code First, Review Second:** Calvin writes the code first (even broken). The AI reviews by **line number**, flags up to 3 bugs/edge cases with guiding questions, and lets Calvin fix them.
5. **Explain-Before-Commit & `AI_LOG.md`:** Before moving milestones, Calvin summarizes what his function does on invalid inputs and answers 2 quick interview-style follow-ups. Maintain a tiny `AI_LOG.md` noting any subtle AI bugs/oversimplifications caught and verified via `pytest` (useful directly for interviews).
