# ProjectKundli

**Kundli Studio** is a full-stack Vedic Astrology (Kundli), Numerology, and Marriage Matchmaking (Kundli Milan) web application built with **React + TypeScript + Tailwind CSS** on the frontend and **Python FastAPI + Astronomy Engine** on the backend.

## Features

- **Profile Management**: Save, view, and delete birth profiles (Name, Gender, Date, Time, and Place of Birth with offline-first city & timezone autocomplete) persisted in local SQLite.
- **Personal Kundli Dashboard**:
  - **Charts & Panchang**: North Indian (Diamond) & South Indian (4×4 Grid) SVG charts for **D1 (Lagna)**, **Chandra (Moon)**, **D9 (Navamsa)**, and **D10 (Dashamsha)**, plus Birth Panchang, Avakahada Chakra, and **Character & Nature** profile.
  - **Planetary Positions**: Degrees, Rashi, Nakshatra & Pada, House, Retrograde/Combust status, Dignity, and D9 positions.
  - **Vimshottari Dasha**: 120-year visual Mahadasha progression bar, Birth Dasha Balance, and Mahadasha → Antardasha timelines.
  - **Pratyantardasha**: Dedicated 3rd-level sub-period explorer with chart-specific briefings, actionable guidance ("What You Should Do"), and Beej Mantras for all 9 Grahas.
  - **Dasha Predictions**: Dedicated page with personalized period predictions for all 9 Mahadashas.
  - **Predictions & Yogas**: Detailed Lagna & Star (Nakshatra) insights across Personality, Career, Finance, Marriage, Health, and Dasha Future Insights, plus Mangal/Kaal Sarp/Sade Sati analysis, Yogas, and **Targeted Horoscope Remedies** (Debt Relief, Joy, Protection, Home Negativity Clearing, and Constant Health Recovery).
  - **Numerology**: Mulank (Birth), Bhagyank (Life Path), Chaldean Namank (Name), Personal Year forecast, Character & Life Essentials, and Lucky Elements.
  - **Daily Routine**: Personalized Monday–Sunday Vedic guide.
- **Match Pairing (Kundli Milan)**:
  - Enter Boy & Girl birth details directly on the page or pick from saved profiles.
  - **36-Point Ashtakoota Gun Milan** breakdown, **Match Quality Indicator** (`OK` / `Good` / `Excellent` / `Caution`), **Chart & Graha Maitri Reasoning**, Manglik compatibility, Couple Predictions, **Married Path Observations**, and Compatibility + Personal Remedies.
- **Plain English | Astrological Toggle**: Switch between everyday plain-English explanations and full planetary/house Vedic terminology, with explicit **`Basis:`** attributions.
- **Mantra Voice & Pronunciation**: Devanagari script, syllable-by-syllable phonetic guide, and browser **Listen / Stop** voice playback.

---

## Tech Stack

- **Backend**: Python 3.11+, FastAPI, Uvicorn, `astronomy-engine`, `timezonefinder`, `geonamescache`, `tzdata`, `httpx`, SQLite
- **Frontend**: React 19, TypeScript, Vite, Tailwind CSS v4, Lucide Icons

---

## Local Setup Instructions

### Prerequisites
- **Python 3.11+** (tested with Python 3.13)
- **Node.js 20+** and **npm**

### 1. Clone the Repository
```bash
git clone https://github.com/vsarvesa/ProjectKundli.git
cd ProjectKundli
```

### 2. Backend Setup (Python FastAPI)

#### Windows (PowerShell)
```powershell
python -m venv backend\.venv
backend\.venv\Scripts\pip.exe install -r backend\requirements.txt
```

#### macOS / Linux
```bash
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt
```

### 3. Frontend Setup (React + Vite)
```bash
cd frontend
npm install
cd ..
```

---

## Running the Application Locally

### Option A: One-Command Launch (Windows PowerShell)
```powershell
.\start.ps1
```
This opens two PowerShell windows for the backend (`http://127.0.0.1:8000`) and frontend (`http://localhost:5173`).

### Option B: Run Manually in Two Terminals

**Terminal 1 — Start Backend (Port 8000):**
```powershell
# Windows
backend\.venv\Scripts\uvicorn.exe app.main:app --app-dir backend --reload --port 8000

# macOS / Linux
backend/.venv/bin/uvicorn app.main:app --app-dir backend --reload --port 8000
```

**Terminal 2 — Start Frontend (Port 5173):**
```bash
cd frontend
npm run dev
```

Open **`http://localhost:5173`** in your browser.

---

## Project Structure

```text
ProjectKundli/
├── backend/
│   ├── app/
│   │   ├── astrology/
│   │   │   ├── constants.py      # Signs, Nakshatras, Dashas, Mantras
│   │   │   ├── kundli.py         # Core astronomical & Kundli calculations
│   │   │   ├── matchmaking.py    # 36-pt Ashtakoota & Married Path analysis
│   │   │   ├── numerology.py     # Mulank, Bhagyank, Chaldean Namank
│   │   │   └── predictions.py    # Lagna, Star & Targeted Remedies engine
│   │   ├── services/
│   │   │   └── geocoding.py      # Offline-first city & timezone lookup
│   │   ├── db.py                 # SQLite profile storage
│   │   └── main.py               # FastAPI routes
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/           # Charts, Dashboard, Matchmaking, MantraPlayer
│   │   ├── api.ts                # Backend API client
│   │   ├── types.ts              # TypeScript interfaces
│   │   └── App.tsx               # Main app shell & Plain/Astro toggle
│   └── package.json
├── start.ps1                     # Windows quick-start script
└── README.md
```
