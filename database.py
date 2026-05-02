import sqlite3
import os

DB_PATH = os.path.expanduser("~/python_projects/motion_camera/motion.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS events (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp   TEXT NOT NULL,
            ax          REAL,
            ay          REAL,
            az          REAL,
            gx          REAL,
            gy          REAL,
            gz          REAL,
            accel_total REAL,
            photo_path  TEXT
        )
    ''')
    conn.commit()
    conn.close()

def save_event(timestamp, ax, ay, az, gx, gy, gz, accel_total, photo_path):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO events 
        (timestamp, ax, ay, az, gx, gy, gz, accel_total, photo_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (timestamp, ax, ay, az, gx, gy, gz, accel_total, photo_path))
    conn.commit()
    conn.close()

def get_events(limit=50):
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT id, timestamp, ax, ay, az, gx, gy, gz, accel_total, photo_path
        FROM events ORDER BY id DESC LIMIT ?
    ''', (limit,))
    rows = cursor.fetchall()
    conn.close()
    return rows
