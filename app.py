import sqlite3
import pandas as pd
from flask import Flask, render_template, request, jsonify, send_file
from datetime import datetime
import os
import csv
import io

app = Flask(__name__)
DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'attendance.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/students', methods=['GET', 'POST'])
def students():
    if request.method == 'GET':
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students ORDER BY roll_no")
        rows = cursor.fetchall()
        conn.close()
        return jsonify([dict(ix) for ix in rows])
    elif request.method == 'POST':
        data = request.json
        name = data.get('name')
        roll = data.get('roll_no')
        conn = get_db()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO students (name, roll_no) VALUES (?,?)", (name, roll))
            conn.commit()
            success = True
            msg = f"{name} added successfully!"
        except sqlite3.IntegrityError:
            success = False
            msg = "Roll number already exists!"
        conn.close()
        return jsonify({"success": success, "message": msg})

@app.route('/api/attendance', methods=['GET', 'POST'])
def attendance():
    date = request.args.get('date', datetime.now().strftime("%Y-%m-%d"))
    if request.method == 'GET':
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT roll_no, name, time, status FROM attendance WHERE date=? ORDER BY roll_no", (date,))
        rows = cursor.fetchall()
        conn.close()
        return jsonify([dict(ix) for ix in rows])
    elif request.method == 'POST':
        data = request.json
        roll = data.get('roll_no')
        name = data.get('name')
        status = data.get('status')
        time_now = datetime.now().strftime("%H:%M:%S")
        
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM attendance WHERE roll_no=? AND date=?", (roll, date))
        if cursor.fetchone():
            success = False
            msg = f"Attendance for {name} already marked today!"
        else:
            cursor.execute('''INSERT INTO attendance (roll_no,name,date,time,status)
                             VALUES (?,?,?,?,?)''', (roll, name, date, time_now, status))
            conn.commit()
            success = True
            msg = f"Marked {name} as {status}"
        conn.close()
        return jsonify({"success": success, "message": msg})

@app.route('/api/attendance/mark_all', methods=['POST'])
def mark_all_present():
    date = datetime.now().strftime("%Y-%m-%d")
    time_now = datetime.now().strftime("%H:%M:%S")
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT roll_no, name FROM students")
    students = cursor.fetchall()
    
    added = 0
    for s in students:
        cursor.execute("SELECT * FROM attendance WHERE roll_no=? AND date=?", (s['roll_no'], date))
        if not cursor.fetchone():
            cursor.execute('''INSERT INTO attendance (roll_no,name,date,time,status)
                             VALUES (?,?,?,?,?)''', (s['roll_no'], s['name'], date, time_now, "Present"))
            added += 1
            
    conn.commit()
    conn.close()
    return jsonify({"success": True, "message": f"Marked {added} remaining students as Present!"})

@app.route('/api/attendance/<roll_no>', methods=['PUT'])
def edit_attendance(roll_no):
    data = request.json
    date = data.get('date')
    status = data.get('status')
    
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("UPDATE attendance SET status=? WHERE roll_no=? AND date=?", (status, roll_no, date))
    if cursor.rowcount > 0:
        success = True
        msg = f"Updated status to {status}."
    else:
        success = False
        msg = "Record not found."
    conn.commit()
    conn.close()
    return jsonify({"success": success, "message": msg})

@app.route('/api/students/<roll_no>', methods=['DELETE'])
def delete_student(roll_no):
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM students WHERE roll_no=?", (roll_no,))
    if cursor.rowcount > 0:
        cursor.execute("DELETE FROM attendance WHERE roll_no=?", (roll_no,)) # clean up history
        conn.commit()
        success = True
        msg = f"Student {roll_no} deleted."
    else:
        success = False
        msg = "Student not found."
    conn.close()
    return jsonify({"success": success, "message": msg})

@app.route('/api/export', methods=['GET'])
def export_data():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT roll_no, name, date, time, status FROM attendance ORDER BY date DESC, roll_no ASC")
    rows = cursor.fetchall()
    conn.close()

    si = io.StringIO()
    cw = csv.writer(si)
    cw.writerow(['Roll Number', 'Name', 'Date', 'Time', 'Status'])
    for r in rows:
        cw.writerow([r['roll_no'], r['name'], r['date'], r['time'], r['status']])
    
    output = io.BytesIO()
    output.write(si.getvalue().encode('utf-8'))
    output.seek(0)
    
    return send_file(
        output,
        mimetype='text/csv',
        as_attachment=True,
        download_name=f'attendance_export_{datetime.now().strftime("%Y%m%d")}.csv'
    )

@app.route('/api/dashboard_stats')
def dashboard_stats():
    conn = get_db()
    df = pd.read_sql_query("SELECT * FROM attendance", conn)
    conn.close()

    if df.empty:
        return jsonify({"error": "No attendance data yet!"})

    today = datetime.now().strftime("%Y-%m-%d")
    today_df = df[df["date"]==today]
    
    today_counts = {"Present": 0, "Absent": 0, "Late": 0}
    if not today_df.empty:
        counts = today_df["status"].value_counts().to_dict()
        today_counts = {"Present": counts.get("Present", 0), "Absent": counts.get("Absent", 0), "Late": counts.get("Late", 0)}

    daily = df.groupby(["date","status"])["name"].count().unstack(fill_value=0)
    for col in ["Present", "Absent", "Late"]:
        if col not in daily.columns:
            daily[col] = 0
            
    dates = daily.index.tolist()
    daily_stats = {
        "dates": dates,
        "Present": daily["Present"].tolist(),
        "Absent": daily["Absent"].tolist(),
        "Late": daily["Late"].tolist()
    }
    
    return jsonify({
        "today_counts": today_counts, 
        "daily_stats": daily_stats, 
        "today_date": today
    })

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
