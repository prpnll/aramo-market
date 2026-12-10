-- v36 tables (run once on the maple-hits D1 before deploying v36). Nothing is ever deleted from them.
CREATE TABLE IF NOT EXISTS scroll_jobs (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id TEXT NOT NULL UNIQUE, created INTEGER NOT NULL,
  item TEXT NOT NULL, item_id INTEGER, stat TEXT NOT NULL, start_roll INTEGER NOT NULL, slots INTEGER NOT NULL, base_cost INTEGER NOT NULL,
  budget INTEGER NOT NULL, gains TEXT NOT NULL, scrolls TEXT, plan TEXT, play TEXT, state TEXT NOT NULL DEFAULT 'active', closed_at INTEGER);
CREATE TABLE IF NOT EXISTS scroll_steps (id INTEGER PRIMARY KEY AUTOINCREMENT, job_id INTEGER NOT NULL, ts INTEGER NOT NULL,
  tier TEXT NOT NULL, price INTEGER NOT NULL, ok INTEGER NOT NULL, void INTEGER NOT NULL DEFAULT 0, void_at INTEGER);
CREATE INDEX IF NOT EXISTS ix_scroll_steps_job ON scroll_steps(job_id);
