from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "employee123"

def initialize_database():
    conn = sqlite3.connect("employee_management.db")
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            department TEXT NOT NULL,
            salary REAL NOT NULL,
            hire_date TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()

initialize_database()

def get_db_connection():
    conn = sqlite3.connect("employee_management.db")
    conn.row_factory = sqlite3.Row
    return conn

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "admin":
            session["user"] = username
            return redirect("/")
        else:
            return "Invalid credentials"
    return render_template("login.html")

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")

# ---------------- DASHBOARD ----------------
@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    total = conn.execute("SELECT COUNT(*) as count FROM employees").fetchone()["count"]
    avg_salary = conn.execute("SELECT AVG(salary) as avg FROM employees").fetchone()["avg"]
    conn.close()
    return render_template("index.html", total=total, avg_salary=avg_salary)

# ---------------- ADD ----------------
@app.route("/add", methods=["GET", "POST"])
def add_employee():
    if "user" not in session:
        return redirect("/login")

    if request.method == "POST":
        name = request.form["name"]
        department = request.form["department"]
        salary = request.form["salary"]
        hire_date = request.form["hire_date"]

        conn = get_db_connection()
        conn.execute("INSERT INTO employees (name, department, salary, hire_date) VALUES (?, ?, ?, ?)",
                     (name, department, salary, hire_date))
        conn.commit()
        conn.close()
        return redirect("/view")

    return render_template("add_employee.html")

# ---------------- VIEW + SEARCH ----------------
@app.route("/view")
def view_employees():
    if "user" not in session:
        return redirect("/login")

    search = request.args.get("search")

    conn = get_db_connection()

    if search:
        employees = conn.execute(
            "SELECT * FROM employees WHERE name LIKE ?",
            ('%' + search + '%',)
        ).fetchall()
    else:
        employees = conn.execute("SELECT * FROM employees").fetchall()

    conn.close()
    return render_template("view_employees.html", employees=employees)

# ---------------- UPDATE ----------------
@app.route("/update/<int:id>", methods=["GET", "POST"])
def update_employee(id):
    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    employee = conn.execute("SELECT * FROM employees WHERE id = ?", (id,)).fetchone()

    if request.method == "POST":
        name = request.form["name"]
        department = request.form["department"]
        salary = request.form["salary"]
        hire_date = request.form["hire_date"]

        conn.execute("UPDATE employees SET name=?, department=?, salary=?, hire_date=? WHERE id=?",
                     (name, department, salary, hire_date, id))
        conn.commit()
        conn.close()
        return redirect("/view")

    return render_template("update_employee.html", employee=employee)

# ---------------- DELETE ----------------
@app.route("/delete/<int:id>")
def delete_employee(id):
    if "user" not in session:
        return redirect("/login")

    conn = get_db_connection()
    conn.execute("DELETE FROM employees WHERE id = ?", (id,))
    conn.commit()
    conn.close()
    return redirect("/view")

if __name__ == "__main__":
    app.run(debug=True)