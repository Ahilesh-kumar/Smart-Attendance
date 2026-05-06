import sqlite3
import pandas as pd
import matplotlib.pyplot as plt

DB = "C:/Users/ADMIN/smart_attendance/database/attendance.db"

def get_data():
    conn = sqlite3.connect(DB)
    df = pd.read_sql_query("SELECT * FROM attendance", conn)
    conn.close()
    return df

def chart1_daily_count():
    df = get_data()
    daily = df.groupby("date")["name"].count()
    plt.figure(figsize=(8, 5))
    daily.plot(kind="bar", color="steelblue")
    plt.title("Daily Attendance Count")
    plt.xlabel("Date")
    plt.ylabel("Students Present")
    plt.tight_layout()
    plt.savefig("C:/Users/ADMIN/smart_attendance/reports/daily_chart.png")
    plt.show()
    print("✅ Daily chart saved!")

def chart2_student_percentage():
    conn = sqlite3.connect(DB)
    total = pd.read_sql_query("SELECT COUNT(*) as total FROM students", conn).iloc[0,0]
    df = pd.read_sql_query("SELECT name, COUNT(*) as days FROM attendance GROUP BY name", conn)
    conn.close()
    df["percentage"] = (df["days"] / 1) * 100
    plt.figure(figsize=(8, 5))
    plt.bar(df["name"], df["percentage"], color=["green","blue","orange"])
    plt.title("Student Attendance Percentage")
    plt.xlabel("Student")
    plt.ylabel("Attendance %")
    plt.tight_layout()
    plt.savefig("C:/Users/ADMIN/smart_attendance/reports/percentage_chart.png")
    plt.show()
    print("✅ Percentage chart saved!")

def chart3_pie_chart():
    df = get_data()
    counts = df["name"].value_counts()
    plt.figure(figsize=(6, 6))
    plt.pie(counts, labels=counts.index, autopct="%1.1f%%", startangle=140)
    plt.title("Attendance Distribution")
    plt.tight_layout()
    plt.savefig("C:/Users/ADMIN/smart_attendance/reports/pie_chart.png")
    plt.show()
    print("✅ Pie chart saved!")

# Run all charts
chart1_daily_count()
chart2_student_percentage()
chart3_pie_chart()
