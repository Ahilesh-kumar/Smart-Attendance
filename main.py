import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('TkAgg')
import matplotlib.pyplot as plt
from datetime import datetime

DB = "C:/Users/ADMIN/smart_attendance/database/attendance.db"

def setup_db():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL, roll_no TEXT UNIQUE NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS attendance (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        roll_no TEXT, name TEXT, date TEXT, time TEXT, 
        status TEXT DEFAULT "Present")''')
    conn.commit()
    conn.close()

def add_student():
    name = input("Enter Student Name: ")
    roll = input("Enter Roll Number: ")
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO students (name, roll_no) VALUES (?,?)", (name, roll))
        conn.commit()
        print(f"✅ {name} added!")
    except sqlite3.IntegrityError:
        print("⚠️ Roll number already exists!")
    conn.close()

def view_students():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM students ORDER BY roll_no")
    rows = cursor.fetchall()
    conn.close()
    print("\n--- Student List ---")
    for r in rows:
        print(f"ID:{r[0]} | Roll:{r[2]} | Name:{r[1]}")

def mark_attendance():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    cursor.execute("SELECT roll_no, name FROM students ORDER BY roll_no")
    students = cursor.fetchall()
    date = datetime.now().strftime("%Y-%m-%d")
    time_now = datetime.now().strftime("%H:%M:%S")

    print("\n========================================")
    print(f"   ATTENDANCE - {date}")
    print("   P = Present | A = Absent | L = Late")
    print("========================================\n")

    added = 0
    skipped = 0

    for roll, name in students:
        cursor.execute("SELECT * FROM attendance WHERE roll_no=? AND date=?", (roll, date))
        if cursor.fetchone():
            print(f"⚠️  {roll} | {name} — Already marked!")
            skipped += 1
            continue
        while True:
            s = input(f"{roll} | {name} → ").strip().upper()
            if s in ["P", "A", "L"]:
                status = {"P": "Present", "A": "Absent", "L": "Late"}[s]
                break
            else:
                print("❌ Enter P, A or L only!")
        cursor.execute('''INSERT INTO attendance (roll_no,name,date,time,status)
                         VALUES (?,?,?,?,?)''', (roll, name, date, time_now, status))
        added += 1
        print(f"   ✅ {status}")

    conn.commit()
    conn.close()
    print(f"\n✅ {added} marked! ⚠️ {skipped} skipped!")

def view_attendance():
    conn = sqlite3.connect(DB)
    cursor = conn.cursor()
    date = datetime.now().strftime("%Y-%m-%d")
    cursor.execute("SELECT roll_no, name, time, status FROM attendance WHERE date=? ORDER BY roll_no", (date,))
    rows = cursor.fetchall()
    conn.close()

    print(f"\n--- Attendance Records: {date} ---")
    print(f"{'Roll':<12} {'Name':<25} {'Time':<10} {'Status'}")
    print("-" * 60)
    for r in rows:
        icon = "✅" if r[3]=="Present" else "❌" if r[3]=="Absent" else "⏰"
        print(f"{r[0]:<12} {r[1]:<25} {r[2]:<10} {icon} {r[3]}")

    # Summary
    present = sum(1 for r in rows if r[3]=="Present")
    absent  = sum(1 for r in rows if r[3]=="Absent")
    late    = sum(1 for r in rows if r[3]=="Late")
    print("-" * 60)
    print(f"✅ Present: {present}  ❌ Absent: {absent}  ⏰ Late: {late}")


def show_charts():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM attendance", conn)
    conn.close()

    if df.empty:
        print("⚠️ No attendance data yet!")
        return

    from matplotlib.patches import Patch
    today = datetime.now().strftime("%Y-%m-%d")
    today_df = df[df["date"]==today]

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    fig.suptitle("Smart Attendance Dashboard", fontsize=16, fontweight='bold')

    # Chart 1 - Pie
    if not today_df.empty:
        counts = today_df["status"].value_counts()
        colors = ["green" if x=="Present" else "red" if x=="Absent"
                  else "orange" for x in counts.index]
        axes[0,0].pie(counts, labels=counts.index, autopct="%1.1f%%",
                    colors=colors, startangle=140)
        axes[0,0].set_title(f"Today's Overview\n{today}", fontweight='bold')

    # Chart 2 - Bar count
    if not today_df.empty:
        status_counts = today_df["status"].value_counts()
        bar_colors = ["green" if x=="Present" else "red" if x=="Absent"
                      else "orange" for x in status_counts.index]
        axes[0,1].bar(status_counts.index, status_counts.values, color=bar_colors)
        axes[0,1].set_title("Today's Count", fontweight='bold')
        axes[0,1].set_ylabel("Number of Students")
        for i, v in enumerate(status_counts.values):
            axes[0,1].text(i, v + 0.3, str(v), ha='center', fontweight='bold')

    # Chart 3 - Daily trend
    daily = df.groupby(["date","status"])["name"].count().unstack(fill_value=0)
    daily.plot(kind="line", ax=axes[1,0], marker='o',
               color={"Present":"green","Absent":"red","Late":"orange"})
    axes[1,0].set_title("Daily Attendance Trend", fontweight='bold')
    axes[1,0].set_xlabel("Date")
    axes[1,0].set_ylabel("Count")
    axes[1,0].tick_params(axis='x', rotation=45)

    # Chart 4 - Absent/Late list
    if not today_df.empty:
        absent_df = today_df[today_df["status"] != "Present"].copy()
        if not absent_df.empty:
            colors = ["red" if x=="Absent" else "orange"
                      for x in absent_df["status"]]
            axes[1,1].barh(absent_df["name"], [1]*len(absent_df), color=colors)
            axes[1,1].set_title("Absent / Late Students Today", fontweight='bold')
            for i, status in enumerate(absent_df["status"]):
                axes[1,1].text(0.05, i, status, va='center',
                               fontsize=9, fontweight='bold', color='white')
            legend = [Patch(color='red', label='Absent'),
                      Patch(color='orange', label='Late')]
            axes[1,1].legend(handles=legend, loc='lower right')
            axes[1,1].set_xlim(0, 1.2)
        else:
            axes[1,1].text(0.5, 0.5, "All Present Today!",
                          ha='center', va='center', fontsize=14,
                          color='green', fontweight='bold')
            axes[1,1].set_title("Absent / Late Students", fontweight='bold')
            axes[1,1].axis('off')

    plt.tight_layout()
    plt.savefig("C:/Users/ADMIN/smart_attendance/reports/dashboard.png")
    plt.show()
    print("✅ Dashboard saved!")
    
def export_excel():
    def edit_attendance():
        conn = sqlite3.connect(DB)
        cursor = conn.cursor()
        date = datetime.now().strftime("%Y-%m-%d")

    roll = input("Enter Roll Number to edit: ").strip().upper()
    
    # Check if attendance exists
    cursor.execute("SELECT * FROM attendance WHERE roll_no=? AND date=?", (roll, date))
    record = cursor.fetchone()
    
    if record:
        print(f"\nFound: {record[2]} | Current Status: {record[5]}")
        print("Enter new status:")
        print("P = Present | A = Absent | L = Late")
        
        while True:
            new = input("New Status: ").strip().upper()
            if new in ["P", "A", "L"]:
                status = {"P":"Present", "A":"Absent", "L":"Late"}[new]
                break
            else:
                print("❌ Enter P, A or L only!")
        
        cursor.execute('''UPDATE attendance SET status=? 
                         WHERE roll_no=? AND date=?''', 
                         (status, roll, date))
        conn.commit()
        print(f"✅ {record[2]} updated to {status} successfully!")
    else:
        print("❌ No attendance record found for this roll number today!")
    
    conn.close()

def main():
    setup_db()
    while True:
        print("\n====== Smart Attendance System ======")
        print("1. Add New Student")
        print("2. View All Students")
        print("3. Mark Attendance (P/A/L)")
        print("4. View Today's Attendance")
        print("5. Show Charts Dashboard")
        print("6. Export to Excel")
        print("7. Edit Wrong Attendance")
        print("0. Exit")
        choice = input("Enter choice: ")

        if choice == "1":
            add_student()
        elif choice == "2":
            view_students()
        elif choice == "3":
            mark_attendance()
        elif choice == "4":
            view_attendance()
        elif choice == "5":
            show_charts()
        elif choice == "6":
            export_excel()
        elif choice == "7":
            edit_attendance()
        elif choice == "0":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid choice!")

main()
