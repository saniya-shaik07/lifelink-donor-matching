CREATE TABLE IF NOT EXISTS donors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL CHECK (age BETWEEN 18 AND 100),
    blood TEXT NOT NULL CHECK (blood IN ('O','A','B','AB')),
    organ TEXT NOT NULL,
    city TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS recipients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    age INTEGER NOT NULL CHECK (age BETWEEN 0 AND 100),
    blood TEXT NOT NULL CHECK (blood IN ('O','A','B','AB')),
    organ TEXT NOT NULL,
    city TEXT NOT NULL,
    urgency INTEGER NOT NULL CHECK (urgency BETWEEN 1 AND 5),
    waiting_days INTEGER NOT NULL CHECK (waiting_days >= 0)
);
