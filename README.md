# ChronoSync – AI-driven Chronobiology System

## Stack
- Backend: FastAPI, SQLModel (SQLite), JWT auth
- Models: TensorFlow (sleep), PyTorch (emotion), Cosinor + SciPy (circadian), YASA/MNE (metrics)
- Frontend: React + Vite + TypeScript

## Setup
### 1) Python (3.11) and backend
```
py -3.11 -m venv .venv
.venv\Scripts\activate
python -m pip install --upgrade pip wheel
pip install -r backend\requirements.txt
uvicorn backend.app.main:app --reload
```
API at http://127.0.0.1:8000

### 2) Node.js and frontend
```
cd frontend
npm i
npm run dev
```
App at http://localhost:5173

## Usage
1) Register/Login (UI or API).
2) Analyze:
   - Sleep: send raw 1D signal or upload EDF from Analyze page.
   - Emotion: send T×C window.
   - Circadian: timestamps + activity.
3) Plans & Recommendations: generate in UI.
4) Progress: dashboard charts and recent history.

## Sleep via EDF
- Analyze page → Sleep (EDF Upload) → choose .edf → Upload & Analyze EDF.
- Pipeline: pick first EEG channel → resample 100 Hz → 30 s epochs → sleep stage per epoch (TF model) → YASA metrics (TST, WASO, SE, stages) → Sleep Score 0–100.

## Data folders
- Sleep: `data/sleep data/`
- Emotion: `data/emotion data/`

## Notes
- Update `backend/app/auth.py` SECRET_KEY before deployment.
- Emotion model folder name should match `backend/app/services/emotion.py` path.
- For Fitbit integration, add OAuth2 app creds and scheduled fetch (can be added on request).


