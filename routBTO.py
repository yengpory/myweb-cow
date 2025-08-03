from flask import Flask, render_template, request, redirect, session, url_for, flash
from werkzeug.security import generate_password_hash, check_password_hash
import re
from dbconCOW import get_db_cursor

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # ຖ້າບໍ່ມີ user_type ໃນ form, ໃຫ້ເປັນ 'user' ເລີຍ
        return handle_user_login()
    
    return render_template('frontend/login.html')

def handle_user_login():
    email = request.form.get('email')
    password = request.form.get('password')
    
    if not email or not password:
        flash('ກະລຸນາປ້ອນອີເມວ ແລະ ລະຫັດຜ່ານ', 'error')
        return redirect(url_for('login'))
        
    try:
        with get_db_cursor() as (conn, cursor):
            cursor.execute("""
                SELECT id, fullname, email, phone, password
                FROM users 
                WHERE email = %s
            """, (email,))
            user = cursor.fetchone()
            
            if user and check_password_hash(user['password'], password):
                session['user_id'] = user['id']
                session['fullname'] = user['fullname']  # ແກ້ໄຂເປັນ fullname ແທນ first_name
                session['email'] = user['email']
                session['phone'] = user['phone']
                session['user_type'] = 'user'
                
                flash('ເຂົ້າສູ່ລະບົບສຳເລັດ!', 'success')
                return redirect(url_for('home_web'))
            
        flash('ອີເມວ ຫຼື ລະຫັດຜ່ານບໍ່ຖືກຕ້ອງ', 'error')
        return redirect(url_for('login'))
        
    except Exception as e:
        flash(f'ເກີດຂໍ້ຜິດພາດ: {str(e)}', 'error')
        return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        try:
            fullname = request.form.get('fullname', '').strip()
            email = request.form.get('email', '').strip().lower()
            phone = request.form.get('phone', '').strip()
            password = request.form.get('password', '')
            confirm_password = request.form.get('confirmPassword', '')

            # ການກວດສອບຂໍ້ມູນ
            if not all([fullname, email, phone, password, confirm_password]):
                flash('ກະລຸນາປ້ອນຂໍ້ມູນໃຫ້ຄົບຖ້ວນ', 'error')
                return render_template('frontend/register.html')

            if len(fullname) < 3:
                flash('ຊື່ຕ້ອງມີຢ່າງໜ້ອຍ 3 ຕົວອັກສອນ', 'error')
                return render_template('frontend/register.html')

            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                flash('ຮູບແບບອີເມວບໍ່ຖືກຕ້ອງ', 'error')
                return render_template('frontend/register.html')

            if not re.match(r"^[0-9]{10,15}$", phone):
                flash('ເບີໂທລະສັບຕ້ອງເປັນຕົວເລກ 10-15 ຕົວ', 'error')
                return render_template('frontend/register.html')

            if len(password) < 6:
                flash('ລະຫັດຜ່ານຕ້ອງມີຢ່າງໜ້ອຍ 6 ຕົວອັກສອນ', 'error')
                return render_template('frontend/register.html')

            if password != confirm_password:
                flash('ລະຫັດຜ່ານບໍ່ກົງກັນ', 'error')
                return render_template('frontend/register.html')

            # ເຊື່ອມຕໍ່ Database
            with get_db_cursor() as (conn, cursor):
                # ກວດສອບວ່າອີເມວ ຫຼື ເບີໂທມີແລ້ວບໍ່
                cursor.execute("""
                    SELECT id FROM users 
                    WHERE email = %s OR phone = %s
                """, (email, phone))
                
                if cursor.fetchone():
                    flash('ອີເມວ ຫຼື ເບີໂທລະສັບນີ້ຖືກໃຊ້ແລ້ວ', 'error')
                    return render_template('frontend/register.html')

                # ເຂົ້າລະຫັດຜ່ານ
                hashed_password = generate_password_hash(password, method='pbkdf2:sha256')

                # ເພີ່ມຂໍ້ມູນຜູ້ໃຊ້ໃໝ່
                cursor.execute("""
                    INSERT INTO users (fullname, email, phone, password, created_at)
                    VALUES (%s, %s, %s, %s, NOW())
                """, (fullname, email, phone, hashed_password))
                
                # ຢືນຢັນການບັນທຶກ
                conn.commit()

            flash('ສະໝັກສະມາຊີກສຳເລັດ! ກະລຸນາເຂົ້າສູ່ລະບົບ', 'success')
            return redirect(url_for('login'))

        except Exception as e:
            print(f"ຂໍ້ຜິດພາດໃນການສະໝັກ: {str(e)}")
            flash('ເກີດຂໍ້ຜິດພາດໃນລະຫວ່າງການສະໝັກ', 'error')
            return render_template('frontend/register.html')

    return render_template('frontend/register.html')

@app.route('/home_web')
def home_web():
    if 'user_id' not in session:
        flash('ກະລຸນາເຂົ້າສູ່ລະບົບກ່ອນ', 'error')
        return redirect(url_for('login'))
    return render_template('frontend/home_web.html')

@app.route('/dashboard')
def admin_dashboard():
    if 'admin_id' not in session:
        flash('ກະລຸນາເຂົ້າສູ່ລະບົບກ່ອນ', 'error')
        return redirect(url_for('login'))
    return render_template('backend/dashboard.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('ທ່ານໄດ້ອອກຈາກລະບົບແລ້ວ', 'success')
    return redirect(url_for('login'))