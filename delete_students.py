import sqlite3

DB = "C:/Users/ADMIN/smart_attendance/database/attendance.db"

conn = sqlite3.connect(DB)
cursor = conn.cursor()

# Delete wrong students
cursor.execute("DELETE FROM students WHERE roll_no = 'CS001'")
cursor.execute("DELETE FROM students WHERE roll_no = 'CS002'")
cursor.execute("DELETE FROM students WHERE roll_no = 'CS003'")

# Also delete their attendance records
cursor.execute("DELETE FROM attendance WHERE roll_no = 'CS001'")
cursor.execute("DELETE FROM attendance WHERE roll_no = 'CS002'")
cursor.execute("DELETE FROM attendance WHERE roll_no = 'CS003'")

conn.commit()
conn.close()
print("✅ Kavisharmitha, John, Priya deleted successfully!")
