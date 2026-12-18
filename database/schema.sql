
PRAGMA foreign_keys = ON;

-- 1. Found Items
CREATE TABLE IF NOT EXISTS Found_Items (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    date_found TEXT NOT NULL,
    location_found TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'STORED'
        CHECK (status IN ('STORED', 'CLAIMED', 'RETURNED', 'DISPOSED')),
    stored_by TEXT
);

-- 2. Missing Reports
CREATE TABLE IF NOT EXISTS Missing_Reports (
    report_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_name TEXT NOT NULL,
    item_name TEXT NOT NULL,
    description TEXT NOT NULL,
    category TEXT NOT NULL,
    date_lost TEXT NOT NULL,
    location_lost TEXT NOT NULL,
    report_date TEXT NOT NULL
);

-- 3. Claims
CREATE TABLE IF NOT EXISTS Claims (
    claim_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    student_name TEXT NOT NULL,
    identifying_details TEXT NOT NULL,
    claim_date TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'PENDING'
        CHECK (status IN ('PENDING', 'APPROVED', 'REJECTED')),
    verified_by TEXT,
    FOREIGN KEY (item_id) REFERENCES Found_Items(item_id)
);

-- 4. History
CREATE TABLE IF NOT EXISTS History (
    event_id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_id INTEGER NOT NULL,
    action TEXT NOT NULL,
    old_status TEXT,
    new_status TEXT,
    event_date TEXT NOT NULL,
    details TEXT,
    FOREIGN KEY (item_id) REFERENCES Found_Items(item_id)
);

-- Indexes for common database searches
CREATE INDEX IF NOT EXISTS idx_found_category
ON Found_Items(category);

CREATE INDEX IF NOT EXISTS idx_found_date
ON Found_Items(date_found);

CREATE INDEX IF NOT EXISTS idx_claim_status
ON Claims(status);

CREATE INDEX IF NOT EXISTS idx_history_item
ON History(item_id);