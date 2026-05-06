import sqlite3
from datetime import datetime

DB = "C:/Users/ADMIN/smart_attendance/database/attendance.db"

def mark_attendance_all():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    
    cursor.execute("SELECT roll_no, name FROM students ORDER BY roll_no")
    students = cursor.fetchall()
    
    date = datetime.now().strftime("%Y-%m-%d")
    time_now = datetime.now().strftime("%H:%M:%S")
    
    print("\n========================================")
    print("   ATTENDANCE MARKING SYSTEM")
    print(f"   Date: {date}")
    print("========================================")
    print("Enter:  P = Present  |  A = Absent  |  L = Late")
    print("========================================\n")
    
    added = 0
    skipped = 0
    
    for roll, name in students:
        # Check already marked
        cursor.execute("SELECT * FROM attendance WHERE roll_no=? AND date=?", (roll, date))
        if cursor.fetchone():
            print(f"⚠️  {roll} | {name} — Already marked, skipping!")
            skipped += 1
            continue
        
        while True:
            status_input = input(f"{roll} | {name} → ").strip().upper()
            if status_input == "P":
                status = "Present"
                break
            elif status_input == "A":
                status = "Absent"
                break
            elif status_input == "L":
                status = "Late"
                break
            else:
                print("❌ Invalid! Enter P, A or L only")
        
        cursor.execute('''INSERT INTO attendance (roll_no, name, date, time, status)
                         VALUES (?,?,?,?,?)''',
                      (roll, name, date, time_now, status))
        added += 1
        print(f"   ✅ {status}")
    
    conn.commit()
    conn.close()
    
    print("\n========================================")
    print(f"✅ {added} students marked!")
    print(f"⚠️ {skipped} already marked, skipped!")
    print("========================================")

def show_summary():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d")
    
    cursor.execute("SELECT status, COUNT(*) FROM attendance WHERE date=? GROUP BY status", (date,))
    rows = cursor.fetchall()
    conn.close()
    
    print("\n===== TODAY'S SUMMARY =====")
    for status, count in rows:
        if status == "Present":
            print(f"✅ Present : {count}")
        elif status == "Absent":
            print(f"❌ Absent  : {count}")
        elif status == "Late":
            print(f"⏰ Late    : {count}")

# Run
mark_attendance_all()
show_summary()
