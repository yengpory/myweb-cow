from getpass import getuser
from flask import render_template, session
from app import app
from dbconCOW import*


@app.route('/dashboard')
def dashboard():
    return render_template('backend/dashboard.html')
@app.route('/staff')
def staff():
    return render_template('backend/staff.html')
@app.route('/analytics')
def analytics():
    return render_template('backend/analytics.html')
@app.route('/settings')
def settings():
    return render_template('backend/settings.html')

@app.route('/users')
def users():
    with getuserCOW() as cur:
        # Optional: Get all users sorted by fullname
        cur.execute("""
            SELECT id, fullname, email, phone
            FROM users
           
        """)
        data = cur.fetchall()
        
    return render_template("backend/users.html", data=data)
