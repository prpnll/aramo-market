-- v49 tables (run once on the maple-hits D1 before deploying v49). Nothing is ever deleted from them.
-- A route edit adds a new version; a hidden run is marked void and stays.
CREATE TABLE IF NOT EXISTS training_routes (ver INTEGER PRIMARY KEY AUTOINCREMENT, slug TEXT NOT NULL, doc TEXT NOT NULL, created INTEGER NOT NULL);
CREATE INDEX IF NOT EXISTS ix_training_routes_slug ON training_routes(slug, ver);
CREATE TABLE IF NOT EXISTS training_runs (id INTEGER PRIMARY KEY AUTOINCREMENT, client_id TEXT NOT NULL UNIQUE, slug TEXT NOT NULL, ver INTEGER,
  started INTEGER NOT NULL, saved INTEGER NOT NULL, splits TEXT NOT NULL, total INTEGER, done INTEGER NOT NULL, void INTEGER NOT NULL DEFAULT 0, void_at INTEGER);
CREATE INDEX IF NOT EXISTS ix_training_runs_slug ON training_runs(slug, id);
