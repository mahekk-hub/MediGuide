# MediGuide — AI Symptom Checker & Care Navigator

Enter your symptoms and MediGuide will:
- **Predict** the most likely conditions, with a confidence score for each
- **Suggest** the right kind of specialist to see
- **Estimate urgency** — emergency, urgent, or routine
- **Recommend nearby hospitals** matched to that specialist
- **Save your history** to your account so you can revisit any past check

Accounts can be created as a **Patient** or a **Doctor**. All results are
persisted to a database per logged-in user.

> ⚠️ **This is a demo / prototype.** Predictions, urgency scoring, specialist
> mapping and hospital listings all come from a small simulated knowledge
> base for illustration. None of it is real medical guidance. If this were a
> real emergency, call your local emergency number immediately.

---

## Project structure

```
AI-Symptom-Checker/
│
├── frontend/          Static HTML/CSS/JS client (no build step required)
├── backend/            Flask REST API + SQLite database
├── ml/                 Training pipeline for the disease-prediction model
├── data/                Static knowledge base (diseases, specialists, hospitals)
├── tests/               Automated tests (unittest)
├── README.md
└── .gitignore
```

See the full tree breakdown at the bottom of this file.

---

## Quick start

### 1. Backend

```bash
cd backend
python -m venv venv && source venv/bin/activate   # optional but recommended
pip install -r requirements.txt
python main.py
```

This starts the API on **http://localhost:5000** and creates
`backend/database/app.db` automatically on first run (tables are created
from `database/schema.sql`).

### 2. Train the ML model (optional but recommended)

The backend works out of the box even without a trained model — it falls
back to rule-based symptom matching. To enable the real ML classifier:

```bash
cd ml
python train.py
```

This regenerates `ml/dataset/symptoms_disease.csv` from `data/diseases.json`
if it doesn't already exist, trains a `RandomForestClassifier`, and saves it
to `ml/saved_models/disease_model.pkl`. The backend picks it up automatically
on the next request — no restart logic needed beyond the next process start.

### 3. Frontend

The frontend is plain static HTML/CSS/JS — no build tools needed. Serve it
with any static file server, for example:

```bash
cd frontend
python -m http.server 8080
```

Then open **http://localhost:8080/login.html** in your browser.

> If your backend runs somewhere other than `http://localhost:5000/api`,
> set `window.API_BASE` before `main.js` loads, e.g. by adding
> `<script>window.API_BASE = "https://your-api.example.com/api";</script>`
> just above the `<script src="js/main.js">` tag in each HTML page.

### 4. Run the tests

```bash
# from the project root
python -m unittest discover -s tests
```

---

## How it works

1. **`frontend/login.html`** — create an account (Patient or Doctor) or log
   in. A JWT is stored in `localStorage` and sent as `Authorization: Bearer
   <token>` on every subsequent API call.
2. **`frontend/index.html`** — enter symptoms (free text with autocomplete,
   or tap a suggested symptom), optionally enter a location, and submit.
3. The frontend calls **`POST /api/symptoms/check`**, which runs, in order:
   - `services/disease_service.py` → predicts candidate diseases
   - `services/specialist_service.py` → maps the top disease to a specialist
   - `services/urgency_service.py` → classifies urgency (red-flag symptoms
     always escalate to "emergency")
   - `services/hospital_service.py` → ranks nearby hospitals by specialist
     match (or ER availability, for emergencies)
   The full result is saved to SQLite (`checks` + `predictions` tables) and
   returned to the frontend in one response.
4. **`frontend/result.html`** — renders the result.
5. **`frontend/history.html`** — lists every past check for the logged-in
   user (scoped by user ID, so accounts never see each other's history);
   tapping a row reopens `result.html` with that check's full detail.
6. A **Help** button (bottom-right "?") is available on every page and
   explains these steps in plain language.

### Why both an ML model and a rule-based fallback?

`backend/services/disease_service.py` tries the trained model first
(`ml/predict.py`). If no model has been trained yet, or loading/predicting
fails for any reason, it transparently falls back to a weighted
symptom-overlap score against `data/diseases.json`. This means the app is
fully functional immediately after cloning, and gets smarter once you run
`ml/train.py`.

### Authentication

Passwords are hashed with PBKDF2-HMAC-SHA256 (150,000 iterations, random
per-user salt) using only the Python standard library — no external bcrypt
dependency required. Sessions are stateless JSON Web Tokens (7-day
expiry) signed with the `JWT_SECRET` environment variable (defaults to a
dev value — **set a real secret in production**).

### Database

SQLite, via the stdlib `sqlite3` module (see `backend/database/schema.sql`):

| Table         | Purpose                                              |
|---------------|-------------------------------------------------------|
| `users`       | Account info + role (`patient` / `doctor`)            |
| `checks`      | One row per "Check symptoms" submission               |
| `predictions` | Ranked disease predictions belonging to each check     |

Tests point the database at a temporary file via the `APP_DB_PATH`
environment variable so they never touch your real `app.db`.

---

## Full directory tree

```
AI-Symptom-Checker/
│
├── frontend/
│   ├── index.html          Symptom entry
│   ├── login.html          Login / register (patient or doctor)
│   ├── history.html        Past checks for the logged-in user
│   ├── result.html         Result of one check
│   ├── css/style.css
│   └── js/
│       ├── main.js         API client, session handling, navbar, help modal
│       ├── login.js
│       ├── symptom.js
│       ├── result.js
│       └── history.js
│
├── backend/
│   ├── main.py              Flask app factory / entry point
│   ├── requirements.txt
│   ├── routes/               auth, symptoms, prediction, specialist, urgency, hospitals, history
│   ├── services/              disease_service, specialist_service, urgency_service, hospital_service
│   ├── models/                 disease_model (knowledge base), database_models (SQLite access)
│   └── database/
│       ├── database.py
│       └── schema.sql
│
├── ml/
│   ├── dataset/symptoms_disease.csv
│   ├── preprocessing.py       vocabulary + synthetic dataset generation
│   ├── train.py                 trains & saves the RandomForest classifier
│   ├── predict.py                loads the model and scores a symptom list
│   └── saved_models/disease_model.pkl
│
├── data/
│   ├── diseases.json          disease → symptoms, specialist, severity
│   ├── specialists.json
│   └── hospitals.json
│
├── tests/
│   ├── test_prediction.py
│   ├── test_urgency.py
│   └── test_api.py
│
├── README.md
└── .gitignore
```
