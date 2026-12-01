-- AI Symptom Checker — database schema (SQLite)

CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt          TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('patient', 'doctor')),
    created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

-- One row per "Check symptoms" submission
CREATE TABLE IF NOT EXISTS checks (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id        INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    symptoms_json  TEXT NOT NULL,       -- JSON array of symptom strings entered by the user
    location       TEXT,                -- free-text location used for hospital search
    urgency_level  TEXT NOT NULL,       -- emergency | urgent | nonurgent
    urgency_text   TEXT NOT NULL,
    specialist     TEXT NOT NULL,
    top_disease    TEXT,
    top_confidence INTEGER,
    hospitals_json TEXT,                -- JSON snapshot of the hospitals shown for this check
    created_at     TEXT NOT NULL DEFAULT (datetime('now'))
);

-- Ranked disease predictions belonging to a check (1 row per candidate disease)
CREATE TABLE IF NOT EXISTS predictions (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    check_id    INTEGER NOT NULL REFERENCES checks(id) ON DELETE CASCADE,
    disease     TEXT NOT NULL,
    confidence  INTEGER NOT NULL,
    rank        INTEGER NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_checks_user ON checks(user_id);
CREATE INDEX IF NOT EXISTS idx_predictions_check ON predictions(check_id);
