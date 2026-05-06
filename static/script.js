document.addEventListener('DOMContentLoaded', () => {
    // Current Date
    const dateOptions = { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' };
    const todayStr = new Date().toISOString().split('T')[0];
    document.getElementById('current-date').innerText = new Date().toLocaleDateString('en-US', dateOptions);

    const historyDateInput = document.getElementById('history-date');
    if (historyDateInput) {
        historyDateInput.value = todayStr;
        historyDateInput.addEventListener('change', loadHistory);
    }

    // Number count up animation
    function animateValue(obj, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = Math.floor(progress * (end - start) + start);
            if (progress < 1) {
                window.requestAnimationFrame(step);
            } else {
                obj.innerHTML = end;
            }
        };
        window.requestAnimationFrame(step);
    }



    // Navigation
    const navLinks = document.querySelectorAll('.nav-links li');
    const sections = document.querySelectorAll('.page-section');
    const pageTitle = document.getElementById('page-title');

    navLinks.forEach(link => {
        link.addEventListener('click', () => {
            navLinks.forEach(l => l.classList.remove('active'));
            link.classList.add('active');
            
            const targetId = link.getAttribute('data-target');
            sections.forEach(sec => sec.classList.remove('active'));
            document.getElementById(targetId).classList.add('active');
            
            pageTitle.innerText = link.innerText;
            
            if(targetId === 'dashboard') loadDashboard();
            if(targetId === 'students') loadStudents();
            if(targetId === 'history') loadHistory();
            if(targetId === 'mark') loadMarkList();
        });
    });

    // Toast Notification
    const showToast = (message, type="info") => {
        const toast = document.getElementById('toast');
        toast.innerText = message;
        toast.className = 'toast'; // reset
        if(type === 'error') toast.style.borderLeft = '4px solid var(--danger)';
        else if(type === 'success') toast.style.borderLeft = '4px solid var(--success)';
        
        setTimeout(() => toast.classList.add('hidden'), 3000);
    };

    // Add Student
    document.getElementById('add-student-form').addEventListener('submit', async (e) => {
        e.preventDefault();
        const name = document.getElementById('student-name').value;
        const roll = document.getElementById('student-roll').value;
        
        try {
            const res = await fetch('/api/students', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({name, roll_no: roll})
            });
            const data = await res.json();
            showToast(data.message, data.success ? 'success' : 'error');
            if(data.success) {
                document.getElementById('add-student-form').reset();
                loadStudents();
            }
        } catch(err) {
            showToast("Failed to add student", "error");
        }
    });

    // Load Students Table
    async function loadStudents() {
        const res = await fetch('/api/students');
        const students = await res.json();
        const tbody = document.getElementById('students-table-body');
        tbody.innerHTML = '';
        students.forEach(s => {
            tbody.innerHTML += `
                <tr>
                    <td>${s.roll_no}</td>
                    <td>${s.name}</td>
                    <td>
                        <button class="action-btn btn-a" onclick="deleteStudent('${s.roll_no}')" title="Delete Student" style="width: 30px; height: 30px; font-size: 14px;">
                            <i class="ri-delete-bin-line"></i>
                        </button>
                    </td>
                </tr>`;
        });
    }

    window.deleteStudent = async (roll) => {
        if(!confirm(`Are you sure you want to delete student ${roll}?`)) return;
        try {
            const res = await fetch(`/api/students/${roll}`, { method: 'DELETE' });
            const data = await res.json();
            showToast(data.message, data.success ? 'success' : 'error');
            if(data.success) {
                loadStudents();
                if(document.getElementById('dashboard').classList.contains('active')) loadDashboard();
            }
        } catch(err) {
            showToast("Failed to delete student", "error");
        }
    };

    // Load History Table
    async function loadHistory() {
        let selectedDate = todayStr;
        if (document.getElementById('history-date')) {
            selectedDate = document.getElementById('history-date').value;
        }
        
        const res = await fetch(`/api/attendance?date=${selectedDate}`);
        const history = await res.json();
        const tbody = document.getElementById('history-table-body');
        tbody.innerHTML = '';
        history.forEach(h => {
            let badge = h.status === 'Present' ? 'badge-present' : (h.status === 'Absent' ? 'badge-absent' : 'badge-late');
            tbody.innerHTML += `
                <tr>
                    <td>${h.roll_no}</td>
                    <td>${h.name}</td>
                    <td>${h.time}</td>
                    <td>
                        <select onchange="editAttendance('${h.roll_no}', '${selectedDate}', this.value)" class="status-badge ${badge}" style="border:none; cursor:pointer; outline:none; appearance:none;">
                            <option value="Present" ${h.status === 'Present' ? 'selected' : ''}>Present</option>
                            <option value="Absent" ${h.status === 'Absent' ? 'selected' : ''}>Absent</option>
                            <option value="Late" ${h.status === 'Late' ? 'selected' : ''}>Late</option>
                        </select>
                    </td>
                </tr>`;
        });
    }

    window.editAttendance = async (roll, date, status) => {
        try {
            const res = await fetch(`/api/attendance/${roll}`, {
                method: 'PUT',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({ date, status })
            });
            const data = await res.json();
            showToast(data.message, data.success ? 'success' : 'error');
            if (data.success) {
                loadHistory();
                if (document.getElementById('dashboard').classList.contains('active')) loadDashboard();
            }
        } catch(err) {
            showToast("Failed to edit attendance", "error");
        }
    };

    // Load Mark Attendance List
    async function loadMarkList() {
        const res = await fetch('/api/students');
        const students = await res.json();
        const container = document.getElementById('mark-list');
        container.innerHTML = '';
        
        students.forEach(s => {
            const div = document.createElement('div');
            div.className = 'student-mark-card';
            div.innerHTML = `
                <div class="student-mark-info">
                    <h4>${s.name}</h4>
                    <span>${s.roll_no}</span>
                </div>
                <div class="action-buttons">
                    <button class="action-btn btn-p" onclick="markAttendance('${s.roll_no}', '${s.name}', 'Present')" title="Present"><i class="ri-check-line"></i></button>
                    <button class="action-btn btn-l" onclick="markAttendance('${s.roll_no}', '${s.name}', 'Late')" title="Late"><i class="ri-timer-line"></i></button>
                    <button class="action-btn btn-a" onclick="markAttendance('${s.roll_no}', '${s.name}', 'Absent')" title="Absent"><i class="ri-close-line"></i></button>
                </div>
            `;
            container.appendChild(div);
        });
    }

    window.markAttendance = async (roll, name, status) => {
        try {
            const res = await fetch('/api/attendance', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({roll_no: roll, name, status})
            });
            const data = await res.json();
            showToast(data.message, data.success ? 'success' : 'error');
            if(data.success && document.getElementById('dashboard').classList.contains('active')) {
                loadDashboard();
            }
        } catch(err) {
            showToast("Failed to mark attendance", "error");
        }
    };

    window.markAllPresent = async () => {
        if (!confirm("Are you sure you want to mark all remaining students as Present?")) return;
        try {
            const res = await fetch('/api/attendance/mark_all', { method: 'POST' });
            const data = await res.json();
            showToast(data.message, data.success ? 'success' : 'error');
            if(document.getElementById('dashboard').classList.contains('active')) loadDashboard();
        } catch(err) {
            showToast("Failed to mark all as present", "error");
        }
    };

    // Chart logic
    let pieChartInstance = null;
    let lineChartInstance = null;
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.font.family = "'Inter', sans-serif";

    async function loadDashboard() {
        const res = await fetch('/api/dashboard_stats');
        const data = await res.json();
        
        if(data.error) {
            document.getElementById('stat-present').innerText = "0";
            document.getElementById('stat-absent').innerText = "0";
            document.getElementById('stat-late').innerText = "0";
            return;
        }

        // Update stats with animation
        animateValue(document.getElementById('stat-present'), 0, data.today_counts.Present, 1000);
        animateValue(document.getElementById('stat-absent'), 0, data.today_counts.Absent, 1000);
        animateValue(document.getElementById('stat-late'), 0, data.today_counts.Late, 1000);

        // Pie Chart
        const pieCtx = document.getElementById('pieChart').getContext('2d');
        if(pieChartInstance) pieChartInstance.destroy();
        pieChartInstance = new Chart(pieCtx, {
            type: 'doughnut',
            data: {
                labels: ['Present', 'Absent', 'Late'],
                datasets: [{
                    data: [data.today_counts.Present, data.today_counts.Absent, data.today_counts.Late],
                    backgroundColor: ['#10b981', '#ef4444', '#f59e0b'],
                    borderWidth: 0,
                    hoverOffset: 4
                }]
            },
            options: {
                cutout: '70%',
                plugins: { legend: { position: 'bottom', labels: { color: '#f8fafc' } } }
            }
        });

        // Line Chart
        const lineCtx = document.getElementById('lineChart').getContext('2d');
        if(lineChartInstance) lineChartInstance.destroy();
        lineChartInstance = new Chart(lineCtx, {
            type: 'line',
            data: {
                labels: data.daily_stats.dates,
                datasets: [
                    {
                        label: 'Present',
                        data: data.daily_stats.Present,
                        borderColor: '#10b981',
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        fill: true,
                        tension: 0.4
                    },
                    {
                        label: 'Absent',
                        data: data.daily_stats.Absent,
                        borderColor: '#ef4444',
                        tension: 0.4
                    }
                ]
            },
            options: {
                scales: {
                    y: { beginAtZero: true, grid: { color: 'rgba(255,255,255,0.05)' } },
                    x: { grid: { display: false } }
                },
                plugins: { legend: { position: 'top' } }
            }
        });
    }

    // Initial load
    loadDashboard();
});
