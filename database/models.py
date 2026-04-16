import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path(__file__).parent / "hiring_app.db"

def get_connection():
    """Get SQLite database connection."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """Initialize database with all tables."""
    conn = get_connection()
    cursor = conn.cursor()

    # Drives table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS drives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            level TEXT NOT NULL CHECK(level IN ('TC', 'STC', 'Manager', 'SM')),
            domain TEXT NOT NULL CHECK(domain IN ('Health', 'CPQ', 'Finance', 'Insurance', 'Comms', 'Common Pool')),
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            total_required INTEGER NOT NULL,
            status TEXT DEFAULT 'Active' CHECK(status IN ('Active', 'Completed', 'Cancelled')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Panelists table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS panelists (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE,
            role TEXT NOT NULL CHECK(role IN ('Manager', 'SM')),
            domain TEXT NOT NULL CHECK(domain IN ('Health', 'CPQ', 'Finance', 'Insurance', 'Comms', 'Common Pool')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Slots table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS slots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            drive_id INTEGER NOT NULL,
            panelist_id INTEGER NOT NULL,
            slot_time TEXT NOT NULL,
            status TEXT DEFAULT 'Available' CHECK(status IN ('Available', 'Booked')),
            candidate_name TEXT,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (drive_id) REFERENCES drives (id),
            FOREIGN KEY (panelist_id) REFERENCES panelists (id),
            UNIQUE(drive_id, panelist_id, slot_time)
        )
    ''')

    # Domains table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS domains (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE CHECK(name IN ('Health', 'CPQ', 'Finance', 'Insurance', 'Comms', 'Common Pool')),
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Insert default domains
    default_domains = [
        ('Health', 'Healthcare domain'),
        ('CPQ', 'Configure-Price-Quote domain'),
        ('Finance', 'Finance domain'),
        ('Insurance', 'Insurance domain'),
        ('Comms', 'Communications domain'),
        ('Common Pool', 'Industries and Core'),
    ]
    
    cursor.execute('SELECT COUNT(*) FROM domains')
    if cursor.fetchone()[0] == 0:
        cursor.executemany('INSERT INTO domains (name, description) VALUES (?, ?)', default_domains)

    conn.commit()
    conn.close()

# Initialize database on module import
init_db()
