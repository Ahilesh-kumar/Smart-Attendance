import sqlite3
import os

os.makedirs("C:/Users/ADMIN/smart_attendance/database", exist_ok=True)

conn = sqlite3.connect("C:/Users/ADMIN/smart_attendance/database/attendance.db")
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        roll_no TEXT UNIQUE NOT NULL
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT NOT NULL,
        name TEXT NOT NULL,
        date TEXT NOT NULL,
        time TEXT NOT NULL,
        status TEXT DEFAULT 'Present'
    )
''')

conn.commit()
conn.close()
print("✅ Database created successfully!")
