from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# This connects Python to your XAMPP MySQL
def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="", 
        database="exam_cell_db"
    )

@app.route('/')
def login():
    return render_template('login.html')

@app.route('/login_process', methods=['POST'])
def login_process():
    username = request.form.get('uname')
    password = request.form.get('psw')
    if username == "admin" and password == "1234":
        return redirect(url_for('dashboard'))
    return "Invalid Credentials! <a href='/'>Try again</a>"

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/student')
def student_module():
    return render_template('student.html')

@app.route('/add_student')
def add_student():
    return render_template('add_student.html')

@app.route('/save_student', methods=['POST'])
def save_student():
    reg = request.form.get('reg_no')
    name = request.form.get('name')
    dept = request.form.get('dept')
    sem = request.form.get('sem')

    db = get_db_connection()
    cursor = db.cursor()
    # Matches your table columns: reg_no, name, department, semester
    query = "INSERT INTO students (reg_no, name, department, semester) VALUES (%s, %s, %s, %s)"
    cursor.execute(query, (reg, name, dept, sem))
    db.commit()
    cursor.close()
    db.close()
    return "Student Saved! <a href='/faculty_dashboard_route'>Back to Dashboard</a>"

@app.route('/view_students')
def view_students():
    db = get_db_connection()
    cursor = db.cursor()
    cursor.execute("SELECT * FROM students")
    data = cursor.fetchall()
    cursor.close()
    db.close()
    return render_template('view_registered_students.html', students=data)
@app.route('/student_login_page')
def student_login_page():
    return render_template('student_login.html')

@app.route('/student_login_process', methods=['POST'])
def student_login_process():
    reg_no = request.form.get('reg_no')
    db = get_db_connection()
    cursor = db.cursor()
    
    # This checks the 'students' table in your phpMyAdmin
    cursor.execute("SELECT * FROM students WHERE reg_no = %s", (reg_no,))
    student = cursor.fetchone()
    
    cursor.close()
    db.close()
    
    if student:
        return render_template('student.html', student=student)
    else:
        return "Invalid Register Number! <a href='/student_login_page'>Try again</a>"
@app.route('/faculty_login_process', methods=['GET', 'POST'])
def faculty_login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Use your custom connection function
        db = get_db_connection()
        cursor = db.cursor()
        
        # Check the faculty table
        query = "SELECT * FROM faculty WHERE email = %s AND password = %s"
        cursor.execute(query, (email, password))
        user = cursor.fetchone()
        
        cursor.close()
        db.close()

        if user:
            # Opens your new dashboard and shows the name (Arun Kumar)
            return render_template('faculty_dashboard.html', faculty_name=user[2])
        else:
            return "Invalid Email or Password! <a href='/'>Try again</a>"
            
    return render_template('login.html')

@app.route('/save_faculty', methods=['POST'])
def save_faculty():
    f_id = request.form.get('f_id')
    name = request.form.get('name')
    email = request.form.get('email')
    password = request.form.get('pass')
    dept = request.form.get('dept')

    db = get_db_connection()
    cursor = db.cursor()

    query = "INSERT INTO faculty (faculty_id, name, email, password, department) VALUES (%s, %s, %s, %s, %s)"
    cursor.execute(query, (f_id, name, email, password, dept))
    
    db.commit()
    cursor.close()
    db.close()
    
    return "Faculty Member Registered Successfully! <a href='/dashboard'>Return to Dashboard</a>"
# --- SEATING ARRANGEMENT ROUTES ---

@app.route('/admin_assign')
def admin_assign():
    return render_template('admin_assign.html')

@app.route('/process_allocation', methods=['POST'])
def process_allocation():
    hall = request.form.get('hall_name')
    limit = int(request.form.get('capacity'))
    
    db = get_db_connection()
    cursor = db.cursor()

    # 1. Get students who don't have a seat yet
    cursor.execute("SELECT reg_no FROM students WHERE reg_no NOT IN (SELECT reg_no FROM seating) LIMIT %s", (limit,))
    students = cursor.fetchall()

    if not students:
        cursor.close()
        db.close()
        return "<h3>No students left to assign!</h3><a href='/admin_assign'>Back</a>"

    # 2. Loop and assign seats
    for i, student in enumerate(students):
        reg_no = student[0]
        seat_label = f"Seat-{i+1}" 
        cursor.execute("INSERT INTO seating (reg_no, hall_name, seat_no, exam_date) VALUES (%s, %s, %s, CURDATE())", 
                       (reg_no, hall, seat_label))
    
    db.commit()
    cursor.close()
    db.close()
    return f"<h3>Success! {len(students)} students assigned to {hall}.</h3><a href='/admin_assign'>Back</a>"

@app.route('/seating_page')
def seating_page():
    return render_template('seating_request.html')

@app.route('/view_seating', methods=['POST'])
def view_seating():
    reg_no = request.form.get('reg_no')
    db = get_db_connection()
    cursor = db.cursor()
    
    query = """
        SELECT students.name, seating.hall_name, seating.seat_no 
        FROM students 
        JOIN seating ON students.reg_no = seating.reg_no 
        WHERE students.reg_no = %s
    """
    cursor.execute(query, (reg_no,))
    result = cursor.fetchone()
    cursor.close()
    db.close()
    
    if result:
        return f"<h2>Student: {result[0]}</h2><p>Hall: {result[1]}</p><p>Seat: {result[2]}</p><a href='/seating_page'>Back</a>"
    else:
        return "<h3>No seat found for this Register Number.</h3><a href='/seating_page'>Try Again</a>"
if __name__ == '__main__':
    app.run(debug=True)