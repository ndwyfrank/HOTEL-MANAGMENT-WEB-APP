from flask import render_template, Flask, request, url_for, flash, redirect,Blueprint,session
from flask_mysqldb import MySQL
from flask_mail import Mail, Message
from datetime import datetime
import uuid
import calendar
from flask_login import login_required
import json
import random
import string
import bcrypt
from email_validator import validate_email, EmailNotValidError
import dns.resolver
from functools import wraps
import pytz
import jsonify
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
app.secret_key = 'many random bytes'
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 465
app.config['MAIL_USERNAME'] = 'nduwayofrank1@gmail.com'
app.config['MAIL_PASSWORD'] = 'youk ikvh ehnp dxdt'
app.config['MAIL_USE_TLS'] = False
app.config['MAIL_USE_SSL'] = True
app.config['MAIL_DEFAULT_SENDER'] = 'nduwayofrank1@gmail.com'
mail = Mail(app)

app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = ''
app.config['MYSQL_DB'] = 'Hotel'
mysql = MySQL(app)

analytics_bp = Blueprint('analytics', __name__)

# Define allowed routes per department
ALLOWED_ROUTES = {
    'booking_graph': ['admin', 'human resource'],
    'guests': ['admin', 'front desk'],
    'bookings': ['admin', 'front desk'],
    'rooms': ['admin', 'front desk', 'housekeeping', 'others'],
    'reservations': ['admin', 'front desk'],
    'customer_service': ['admin', 'front desk', 'others','human resource'],
    'bill': ['admin', 'front desk'],
    'stock_management': ['admin', 'housekeeping'],
    'profile': ['admin', 'front desk', 'human resource', 'housekeeping', 'others'],
    'logout': ['admin', 'front desk', 'human resource', 'housekeeping', 'others'],
    'insert_guest': ['admin', 'front desk'],
    'return_guest': ['admin', 'front desk'],
    'delete_guest': ['admin', 'front desk'],
    'update_guest': ['admin', 'front desk'],
    'send_email': ['admin', 'front desk'],
    'update_booking_dates': ['admin', 'front desk'],
    'check_out': ['admin', 'front desk'],
    'make_reservation': ['admin', 'front desk'],
    'update_reservation': ['admin', 'front desk'],
    'cancel_reservation': ['admin', 'front desk'],
    'book_reservation': ['admin', 'front desk'],
    'insert_room': ['admin', 'front desk', 'housekeeping', 'others'],
    'update_room': ['admin', 'front desk', 'housekeeping', 'others'],
    'delete_room': ['admin', 'front desk', 'housekeeping', 'others'],
    'toggle_cleaned': ['admin', 'front desk', 'housekeeping', 'others'],
    'Add_service': ['admin', 'front desk', 'others'],
    'cancel_service': ['admin', 'front desk', 'others'],
    'complete_service': ['admin', 'front desk', 'others'],
    'pay_service': ['admin', 'front desk', 'others'],
    'pay': ['admin', 'front desk'],
    'add_item': ['admin', 'housekeeping'],
    'edit_item': ['admin', 'housekeeping'],
    'delete_item': ['admin', 'housekeeping'],
    'add_quantity': ['admin', 'housekeeping'],
    'reduce_quantity': ['admin', 'housekeeping'],
    'add_department': ['admin'],
    'edit_department': ['admin'],
    'delete_department': ['admin'],
    'Add_worker': ['admin'],
    'edit_worker': ['admin'],
    'delete_worker': ['admin'],
}

# Default routes for departments
DEFAULT_ROUTES = {
    'admin': 'booking_graph',
    'front desk': 'guests',
    'human resource': 'booking_graph',
    'housekeeping': 'rooms',
    'others': 'rooms',
}

def restrict_access(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('Please log in to access this page.', 'danger')
            return redirect(url_for('login'))
        
        department = session.get('department', '').lower()
        route_name = f.__name__
        
        if route_name in ['login', 'register']:
            return f(*args, **kwargs)
        
        if not department or department not in ALLOWED_ROUTES.get(route_name, []):
            flash('You do not have permission to access this page.', 'danger')
            default_route = DEFAULT_ROUTES.get(department, 'login')
            return redirect(url_for(default_route))
        
        return f(*args, **kwargs)
    return decorated_function

def generate_id():
    timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
    random_part = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f"{timestamp}_{random_part}"

@app.route('/')
@restrict_access
def booking_graph():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    booking_year = request.args.get('booking_year')
    payment_year = request.args.get('payment_year')

    cur.execute("SELECT DISTINCT YEAR(CHECK_IN_DATE) FROM bookings ORDER BY 1 DESC")
    booking_years = [row[0] for row in cur.fetchall()]
    
    cur.execute("SELECT DISTINCT YEAR(DATE) FROM bills WHERE PAYED = 'Y' ORDER BY 1 DESC")
    payment_years = [row[0] for row in cur.fetchall()]

    line_labels = []
    line_data = []
    if booking_year:
        cur.execute("""
            SELECT MONTH(CHECK_IN_DATE), COUNT(*) 
            FROM bookings
            WHERE YEAR(CHECK_IN_DATE) = %s
            GROUP BY MONTH(CHECK_IN_DATE)
            ORDER BY MONTH(CHECK_IN_DATE)
        """, (booking_year,))
        raw = cur.fetchall()
        line_labels = [calendar.month_name[m] for m, _ in raw]
        line_data = [cnt for _, cnt in raw]

    cur.execute("""
        SELECT ROOM_TYPE, COUNT(*) 
        FROM room 
        WHERE booked = 'Y'
        GROUP BY ROOM_TYPE
    """)
    raw = cur.fetchall()
    pie_labels = [row[0] for row in raw] if raw else []
    pie_data = [row[1] for row in raw] if raw else []

    payment_labels = []
    payment_data = []
    if payment_year:
        cur.execute("""
            SELECT MONTH(DATE), SUM(TOTAL_PRICE)
            FROM bills
            WHERE PAYED = 'Y' 
            AND YEAR(DATE) = %s
            GROUP BY MONTH(DATE)
            ORDER BY MONTH(DATE)
        """, (payment_year,))
        raw = cur.fetchall()
        payment_labels = [calendar.month_name[m] for m, _ in raw]
        payment_data = [float(tot) for _, tot in raw]

    cur.execute("SELECT * FROM WORKERS")
    workers = cur.fetchall()

    cur.execute("SELECT DEPT_ID, DEPT_NAME FROM department")
    departments = [dict(zip(('DEPT_ID', 'DEPT_NAME'), row)) for row in cur.fetchall()]

    cur.close()

    return render_template(
        'booking_graph.html',
        line_labels=line_labels,
        line_data=line_data,
        pie_labels=pie_labels,
        pie_data=pie_data,
        payment_labels=payment_labels,
        payment_data=payment_data,
        booking_years=booking_years,
        payment_years=payment_years,
        selected_booking_year=booking_year,
        selected_payment_year=payment_year,
        workers=workers,
        departments=departments,
        department=department
    )

@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password'].encode('utf-8')

        hashed_password = bcrypt.hashpw(password, bcrypt.gensalt()).decode('utf-8')

        cur = mysql.connection.cursor()
        try:
            cur.execute("SELECT User_name, Email FROM login WHERE User_name = %s OR Email = %s", (username, email))
            existing_user = cur.fetchone()

            if existing_user:
                flash('Username or email already exists', 'danger')
                return redirect(url_for('register'))

            cur.execute("SELECT EMAIL FROM workers WHERE EMAIL = %s", (email,))
            existing_worker = cur.fetchone()

            if not existing_worker:
                flash('Email not found', 'danger')
                return redirect(url_for('register'))

            login_id = generate_id()
            cur.execute(
                "INSERT INTO login (Login_id, User_name, Email, password) VALUES (%s, %s, %s, %s)",
                (login_id, username, email, hashed_password)
            )
            mysql.connection.commit()
            flash('Registered successfully Please log in.', 'danger')
            return redirect(url_for('login'))
        except Exception as e:
            flash('Database error occurred', 'danger')
            app.logger.error(f"Database error in register route: {str(e)}")
            return redirect(url_for('register'))
        finally:
            cur.close()
    return render_template('login.html')

@app.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check for missing inputs
        if not username or not password:
            flash('Username and password are required', 'danger')
            return redirect(url_for('login'))

        cur = None
        try:
            cur = mysql.connection.cursor()
            # Fetch user data in a single query
            cur.execute("SELECT User_name, Email, password FROM login WHERE User_name = %s", (username,))
            user = cur.fetchone()
            
            if not user:
                flash('Invalid username or password', 'danger')
                return redirect(url_for('login'))

            stored_username, email, stored_hash = user
            
            # Convert stored_hash to bytes if necessary
            if isinstance(stored_hash, str):
                stored_hash = stored_hash.encode('utf-8')
            elif not isinstance(stored_hash, bytes):
                flash('Invalid password format in database', 'danger')
                return redirect(url_for('login'))
            
            # Verify password
            if not bcrypt.checkpw(password.encode('utf-8'), stored_hash):
                flash('Invalid username or password', 'danger')
                return redirect(url_for('login'))
            
            # Fetch department
            cur.execute("SELECT department FROM workers WHERE email = %s", (email,))
            department_result = cur.fetchone()
            department = department_result[0] if department_result and isinstance(department_result, tuple) else None
            app.logger.info(f"Department value: {department}, type: {type(department)}")
            
            # Set session variables
            session['username'] = stored_username
            session['department'] = department
            session.permanent = 'remember' in request.form
            app.logger.info(f"Session department: {session.get('department')}, type: {type(session.get('department'))}")
            
            # Flash success message and redirect based on department
            flash(f'Login successful! Department: {department if department else "None"}', 'success')
            if department and department.lower() == 'front desk':
                return redirect(url_for('guests', department=department))
            elif department and department.lower() == 'human resource':
                return redirect(url_for('booking_graph', department=department))
            elif department and department.lower() in ['housekeeping', 'others']:
                return redirect(url_for('rooms', department=department))
            elif department and department.lower() == 'admin':
                return redirect(url_for('booking_graph', department=department))
            else:
                app.logger.info(f"Redirecting to dashboard, department: {department}")
                return redirect(url_for('booking_graph', department=department))
                
        except Exception as e:
            flash('Database error occurred', 'danger')
            app.logger.error(f"Database error in login route: {str(e)}")
            return redirect(url_for('login'))
        finally:
            if cur is not None:
                cur.close()
    
    return render_template('login.html')


@app.route('/profile')
@restrict_access
def profile():
    department = request.args.get('department', session.get('department', 'Unknown'))
    return render_template('profile.html', username=session.get('username'), department=department)

@app.route('/guest')
@restrict_access
def guests():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    # Order customers by CHECKED_IN (Y first) and then by CUSTOMER_ID DESC
    cur.execute("SELECT * FROM customers ORDER BY CHECKED_IN DESC, CUSTOMER_ID DESC")
    data = cur.fetchall()
    cur.execute("SELECT * FROM room WHERE BOOKED='N'")
    Rooms = cur.fetchall()
    today = datetime.now().date()
    cur.execute("SELECT COUNT(*) FROM bookings WHERE DATE(CHECK_IN_DATE) = %s", (today,))
    count_today = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM customers")
    All_customers = cur.fetchone()[0]
    # Reuse All_customers for result to avoid duplicate query
    result = All_customers
    Time = datetime.now().date()
    cur.close()
    return render_template('guests.html', customers=data, count=result, time=Time, rooms=Rooms, count_today=count_today, All_customers=All_customers, department=department)

@app.route('/insert_guest', methods=['POST'])
@restrict_access
def insert_guest():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = None
    try:
        if request.method != "POST":
            return redirect(url_for('guests'))
        random_guest_id = generate_id()
        random_booking_id = generate_id()
        name = request.form.get('names', '').strip()
        phone = request.form.get('phone', '').strip()
        email = request.form.get('email', '').strip()
        nationality = request.form.get('nationality', '').strip()
        room_id = request.form.get('room_id', '').strip()
        desired_check_out_date = request.form.get('Desired_check_out_date', '').strip()
        initial_payment = request.form.get('initial_payment', '').strip()
        if not all([name, phone, email, nationality, room_id, desired_check_out_date]):
            flash("All fields are required", "danger")
            return redirect(url_for('guests'))
        check_in_date = datetime.now().date()
        cur = mysql.connection.cursor()
        cur.execute("SELECT ROOM_NUM FROM room WHERE ROOM_ID=%s", (room_id,))
        result = cur.fetchone()
        if not result:
            flash("Invalid Room ID", "danger")
            return redirect(url_for('guests'))
        room_num = result[0]
        msg = Message(
            subject='ROOM BOOKING',
            sender='noreply@intareguest.com',
            recipients=[email]
        )
        msg.body = f"""Dear {name},
We are so excited to confirm that your booking was successful!
Details:
- Room: {room_num}
- Check-in: {check_in_date}
- Desired Check-out: {desired_check_out_date}
Thank you for choosing us!"""
        mail.send(msg)
        cur.execute("""
            INSERT INTO customers 
            (CUSTOMER_ID, Names, Phone, Email, Nationality, checked_in)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (random_guest_id, name, phone, email, nationality, "Y"))
        cur.execute("""
            INSERT INTO bookings 
            (BOOKINGS_ID, CUSTOMER_ID, ROOM_ID, CHECK_IN_DATE, DESIRED_CHECK_OUT, initial_payment)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (random_booking_id, random_guest_id, room_id, check_in_date, desired_check_out_date, initial_payment))
        cur.execute("UPDATE room SET BOOKED='Y' WHERE ROOM_ID=%s", (room_id,))
        mysql.connection.commit()
        flash("Guest added successfully", "success")
    except Exception as e:
        mysql.connection.rollback()
        flash(f"Error: {str(e)}", "danger")
    finally:
        if cur:
            cur.close()
    return redirect(url_for('guests'))

@app.route('/send_email/<string:customer_id>', methods=['POST'])
@restrict_access
def send_email(customer_id):
    cur = None
    try:
        # Query guest email from database
        cur = mysql.connection.cursor()
        cur.execute("SELECT EMAIL FROM customers WHERE CUSTOMER_ID=%s", (customer_id,))
        email_result = cur.fetchone()

        if not email_result:
            flash('Guest not found.', 'danger')
            return redirect(url_for('guests'))

        recipient_email = email_result[0]  # Extract email from tuple

        # Get form data
        email_subject = request.form.get('email_subject', 'No Subject')
        email_body = request.form.get('email_body', 'No body content provided.')

        # Validate inputs
        if not email_subject or not email_body:
            flash('Subject and message are required.', 'danger')
            return redirect(url_for('guests'))

        # Sanitize inputs
        email_subject = email_subject.strip()[:255]
        email_body = email_body.strip()[:5000]

        # Create and send email
        msg = Message(subject=email_subject,
                      sender=app.config['MAIL_DEFAULT_SENDER'],
                      recipients=[recipient_email],
                      body=email_body)
        mail.send(msg)

        flash(f'Email successfully sent to {recipient_email}!', 'success')
    except Exception as e:
        flash(f'Failed to send email: {str(e)}', 'danger')
    finally:
        if cur:
            cur.close()

    return redirect(url_for('guests'))

@app.route('/return', methods=['POST'])
@restrict_access
def return_guest():
    department = request.args.get('department', session.get('department', 'Unknown'))
    try:
        room_id = request.form['room_id']
        CUSTOMER_ID = request.form['CUSTOMER_ID']
        check_in_date = datetime.now().date()
        desired_check_out_date = request.form['Desired_check_out_date']
        initial_payment = request.form['initial_payment']
        cur = mysql.connection.cursor()
        cur.execute("SELECT Email FROM Customers WHERE CUSTOMER_ID=%s", (CUSTOMER_ID,))
        email_result = cur.fetchone()
        if email_result is None:
            flash("Customer email not found", "danger")
            return redirect(url_for('guests'))
        email = email_result[0]
        cur.execute("SELECT Names FROM Customers WHERE CUSTOMER_ID=%s", (CUSTOMER_ID,))
        name_result = cur.fetchone()
        if name_result is None:
            flash("Customer name not found", "danger")
            return redirect(url_for('guests'))
        name = name_result[0]
        cur.execute("SELECT ROOM_NUM FROM room WHERE ROOM_ID=%s", (room_id,))
        room_result = cur.fetchone()
        if room_result is None:
            flash("Invalid Room ID", "danger")
            return redirect(url_for('guests'))
        room_num = room_result[0]
        msg = Message(
            subject='ROOM BOOKING',
            sender='noreply@intareguest.com',
            recipients=[email]
        )
        msg.body = (
            f"Dear {name},\n\n"
            f"Thank you so much for visiting us again! We are delighted to confirm that your booking was successful. "
            f"Here are your booking details:\n\n"
            f"Room: {room_num}\nCheck-in Date: {check_in_date}\nDesired Check-out Date: {desired_check_out_date}\n\n"
            f"We can't wait to welcome you and make your stay memorable. Thank you for choosing our service. "
            f"Your comfort and happiness are our top priority!\n\n"
            f"Warm regards,\nThe Team"
        )
        mail.send(msg)
        bookings_id = generate_id()
        cur.execute(
            """
            INSERT INTO bookings 
            (BOOKINGS_ID, CUSTOMER_ID, ROOM_ID, CHECK_IN_DATE, DESIRED_CHECK_OUT, initial_payment)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (bookings_id, CUSTOMER_ID, room_id, check_in_date, desired_check_out_date, initial_payment)
        )
        cur.execute("UPDATE room SET BOOKED = 'Y' WHERE ROOM_ID = %s", (room_id,))
        cur.execute("UPDATE customers SET checked_in = 'Y' WHERE CUSTOMER_ID = %s", (CUSTOMER_ID,))
        mysql.connection.commit()
        cur.close()
        flash("Data processed successfully", "success")
        return redirect(url_for('guests'))
    except Exception as e:
        flash(f"An error occurred: {e}", "danger")
        return redirect(url_for('guests'))

@app.route("/delete_guest/<string:id_data>")
@restrict_access
def delete_guest(id_data):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT ROOM_ID FROM bookings WHERE CUSTOMER_ID=%s", (id_data,))
    room_id = cur.fetchone()
    cur.execute("DELETE FROM customers WHERE CUSTOMER_ID=%s", (id_data,))
    if room_id:
        cur.execute("UPDATE Room SET BOOKED='N' WHERE ROOM_ID=%s", (room_id[0],))
    mysql.connection.commit()
    flash("Guest and their booking details have been deleted successfully.", "success")
    cur.close()
    return redirect(url_for('guests'))

@app.route("/update_guest", methods=['POST'])
@restrict_access
def update_guest():
    department = request.args.get('department', session.get('department', 'Unknown'))
    if request.method == 'POST':
        id_data = request.form['CUSTOMER_ID']
        name = request.form['names']
        phone = request.form['phone']
        email = request.form['email']
        nationality = request.form['nationality']
        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE customers 
            SET Names=%s, Phone=%s, Email=%s, Nationality=%s 
            WHERE CUSTOMER_ID=%s
        """, (name, phone, email, nationality, id_data))
        mysql.connection.commit()
        cur.close()
        flash("Data updated successfully", "success")
        return redirect(url_for('guests'))
    return redirect(url_for('guests'))

@app.route('/booking')
@restrict_access
def bookings():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT 
            b.BOOKINGS_ID,
            c.names AS customer_name,
            r.room_num AS room_number,
            b.check_in_date,
            b.DESIRED_CHECK_OUT,
            b.check_out_date,
            b.initial_payment
        FROM bookings b
        JOIN customers c ON b.customer_id = c.customer_id
        JOIN room r ON b.room_id = r.room_id
        ORDER BY CASE WHEN b.check_out_date IS NULL THEN 0 ELSE 1 END, b.BOOKINGS_ID DESC
    """)
    booking_data = cur.fetchall()
    today = datetime.now().date()
    time = today  # Note: 'time' is set to date only; consider using datetime.now() for time
    cur.execute("SELECT COUNT(*) FROM bookings WHERE DATE(CHECK_IN_DATE) = %s", (today,))
    count_today = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM bookings WHERE DATE(CHECK_OUT_DATE) = %s", (today,))
    Out = cur.fetchone()[0]
    cur.close()
    return render_template('booking.html', bookings=booking_data, count=count_today, date=today, Out=Out, time=time, department=department)

@app.route('/rooms')
@restrict_access
def rooms():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM Room ORDER BY Cleaned ASC, ROOM_NUM ASC")
    room_data = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM Room")
    All = cur.fetchone()[0]
    today = datetime.now().date()
    cur.execute("SELECT COUNT(*) FROM Room WHERE BOOKED='Y'")
    count = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM Room WHERE BOOKED='R'")
    Reserved = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM Room WHERE Cleaned='N'")
    Dirty = cur.fetchone()[0]
    cur.close()
    return render_template('rooms.html', rooms=room_data, Count=count, all=All, Reserved=Reserved, time=today, Dirty=Dirty, department=department)

@app.route('/insert_room', methods=['POST'])
@restrict_access
def insert_room():
    department = request.args.get('department', session.get('department', 'Unknown'))
    room_num = request.form['Room_num']
    room_type = request.form['Room_Type']
    price = request.form['Price']
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM Room WHERE ROOM_NUM = %s", (room_num,))
    existing_room = cur.fetchone()
    if existing_room:
        flash(f"Room number {room_num} already exists!", "danger")
        cur.close()
        return redirect(url_for('rooms'))
    flash("Room added successfully", "success")
    random_id = generate_id()
    cur.execute(
        "INSERT INTO Room (ROOM_ID, ROOM_NUM, ROOM_TYPE, PRICE) VALUES (%s, %s, %s, %s)",
        (random_id, room_num, room_type, price)
    )
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('rooms'))

@app.route('/update_room', methods=['POST'])
@restrict_access
def update_room():
    department = request.args.get('department', session.get('department', 'Unknown'))
    if request.method == 'POST':
        flash("Room updated successfully", "success")
        room_id = request.form['CUSTOMER_ID']
        room_num = request.form['Room_num']
        room_type = request.form['Room_Type']
        price = request.form['Price']
        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE Room
            SET ROOM_NUM=%s, ROOM_TYPE=%s, PRICE=%s
            WHERE ROOM_ID=%s
        """, (room_num, room_type, price, room_id))
        mysql.connection.commit()
        cur.close()
        return redirect(url_for('rooms'))
    return redirect(url_for('rooms'))

@app.route('/delete_room/<string:room_id>')
@restrict_access
def delete_room(room_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT BOOKED FROM Room WHERE ROOM_ID = %s", (room_id,))
    room = cur.fetchone()
    if not room:
        flash("Room not found.", "danger")
        cur.close()
        return redirect(url_for('rooms'))
    if room[0] != 'N':
        flash("Cannot delete room. It is not vacant.", "danger")
        cur.close()
        return redirect(url_for('rooms'))
    try:
        cur.execute("DELETE FROM bills WHERE room_id = %s", (room_id,))
        cur.execute("DELETE FROM Room WHERE ROOM_ID = %s", (room_id,))
        mysql.connection.commit()
        flash("Room and its related billing records deleted successfully.", "success")
    except Exception as e:
        mysql.connection.rollback()
        flash(f"Error deleting room: {str(e)}", "danger")
    finally:
        cur.close()
    return redirect(url_for('rooms'))

@app.route('/update_booking_dates', methods=['POST'])
@restrict_access
def update_booking_dates():
    department = request.args.get('department', session.get('department', 'Unknown'))
    try:
        booking_id = request.form['booking_id']
        check_in_date = request.form['check_in_date']
        desired_check_out = request.form['desired_check_out']
        check_out_date = request.form.get('check_out_date') or None
        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE bookings 
            SET CHECK_IN_DATE = %s,
                DESIRED_CHECK_OUT = %s,
                CHECK_OUT_DATE = %s
            WHERE BOOKINGS_ID = %s
        """, (check_in_date, desired_check_out, check_out_date, booking_id))
        mysql.connection.commit()
        cur.close()
        flash("Booking updated successfully.", "success")
    except Exception as e:
        mysql.connection.rollback()
        flash(f"Error updating booking: {str(e)}", "danger")
    return redirect(url_for('bookings'))

@app.route('/check_out/<string:booking_id>', methods=['POST'])
@restrict_access
def check_out(booking_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    try:
        check_out_date_str = request.form['check_out_date']
        cur = mysql.connection.cursor()
        cur.execute("SELECT CUSTOMER_ID, ROOM_ID, CHECK_IN_DATE, initial_payment FROM bookings WHERE BOOKINGS_ID=%s", (booking_id,))
        booking = cur.fetchone()
        if not booking:
            flash("Booking not found", "danger")
            return redirect(url_for('bookings'))
        customer_id, room_id, check_in_date, initial_payment = booking
        initial_payment = float(initial_payment) if initial_payment is not None else 0.0
        if isinstance(check_in_date, datetime):
            check_in_date = check_in_date.date()
        elif isinstance(check_in_date, str):
            check_in_date = datetime.strptime(check_in_date, '%Y-%m-%d').date()
        check_out_date = datetime.strptime(check_out_date_str, '%Y-%m-%d').date()
        if check_out_date < check_in_date:
            flash("Check-out date cannot be before check-in date.", "danger")
            return redirect(url_for('bookings'))
        cur.execute("SELECT Email, Names FROM Customers WHERE CUSTOMER_ID=%s", (customer_id,))
        customer = cur.fetchone()
        if not customer:
            flash("Customer not found", "danger")
            return redirect(url_for('bookings'))
        email, name = customer
        cur.execute("UPDATE customers SET checked_in = 'N' WHERE CUSTOMER_ID = %s", (customer_id,))
        cur.execute("SELECT PRICE FROM room WHERE ROOM_ID=%s", (room_id,))
        room_price = cur.fetchone()
        if not room_price:
            flash("Room not found", "danger")
            return redirect(url_for('bookings'))
        room_price = float(room_price[0])
        cur.execute("UPDATE room SET BOOKED='N', Cleaned='N' WHERE ROOM_ID=%s", (room_id,))
        stay_duration = (check_out_date - check_in_date).days or 1
        room_charge = stay_duration * room_price
        cur.execute("""
            UPDATE bookings 
            SET CHECK_OUT_DATE=%s 
            WHERE BOOKINGS_ID=%s
        """, (check_out_date, booking_id))
        cur.execute("""
            SELECT SERVICE, price, CUSTOMER_SERVICE_ID 
            FROM customer_service 
            WHERE CUSTOMER_ID=%s AND PAYED='N'
        """, (customer_id,))
        unpaid_services = cur.fetchall()
        services_list = []
        total_service_price = 0.0
        if unpaid_services:
            services_list = [{"service": service[0], "price": float(service[1])} for service in unpaid_services]
            total_service_price = sum(service['price'] for service in services_list)
        services_list.append({"service": "Room Charge", "price": room_charge})
        total_price_before_initial = total_service_price + room_charge
        total_price = max(total_price_before_initial, 0.0)
        bill_id = generate_id()
        date_today = datetime.now().date()
        cur.execute("""
            INSERT INTO bills (BILLS_ID, CUSTOMER_ID, SERVICES, TOTAL_PRICE, PAYED, DATE, Days, room_id, initial_payment) 
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (bill_id, customer_id, json.dumps(services_list), total_price, 'N', date_today, stay_duration, room_id, initial_payment))
        mysql.connection.commit()
        msg = Message(
            subject='Check-Out Confirmation',
            sender='noreply@intareguest.com',
            recipients=[email]
        )
        msg.body = (
            f"Dear {name},\n\n"
            f"Thank you for staying with us. We confirm that your check-out was successful.\n"
            f"Check-out Date: {check_out_date.strftime('%Y-%m-%d')}\n"
            f"Room Charge: ${room_charge:.2f}\n"
            f"Services Charge: ${total_service_price:.2f}\n"
            f"Initial Payment: ${initial_payment:.2f}\n"
            f"Total Bill: ${total_price:.2f}\n"
            f"We hope to welcome you back soon!\n\n"
            f"Best regards,\n"
            f"Your Hotel Team"
        )
        mail.send(msg)
        flash("Guest checked out successfully, room status updated, and services billed.", "success")
        return redirect(url_for('bill'))
    except Exception as e:
        mysql.connection.rollback()
        flash(f"An error occurred during checkout: {str(e)}", "danger")
        return redirect(url_for('bookings'))
    finally:
        cur.close()

@app.route('/reservations')
@restrict_access
def reservations():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM reservations ORDER BY ARRIVAL_DATE ASC")
    reservations_data = cur.fetchall()
    cur.execute("SELECT * FROM room WHERE BOOKED = 'N'")
    available_rooms = cur.fetchall()
    today = datetime.now().date()  # Current date: May 20, 2025
    cur.execute("SELECT COUNT(*) FROM reservations WHERE DATE(ARRIVAL_DATE) = %s", (today,))
    count_today = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM reservations")
    All_reservation = cur.fetchone()[0]
    cur.close()
    return render_template('reservations.html', reservations=reservations_data, rooms=available_rooms, count=count_today, time=today, All_reservation=All_reservation, department=department)

@app.route('/make_reservation', methods=['POST'])
@restrict_access
def make_reservation():
    department = request.args.get('department', session.get('department', 'Unknown'))
    flash("Reservation made successfully!", "success")
    customer_name = request.form['names']
    phone = request.form['phone']
    email = request.form['email']
    room_num = request.form['room_Number']
    check_in_date = request.form['Arrival_Date']
    initial_payment = request.form['initial_payment']
    reservation_id = generate_id()
    date = datetime.now().date()
    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO reservations (RESERVATIONS_ID, NAMES, PHONE, EMAIL, ROOM_NUM, ARRIVAL_DATE, INITIAL_PAYMENT, DATE) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                (reservation_id, customer_name, phone, email, room_num, check_in_date, initial_payment, date))
    cur.execute("UPDATE room SET BOOKED='R' WHERE ROOM_NUM=%s", (room_num,))
    mysql.connection.commit()
    cur.close()
    msg = Message(
        "Your Reservation Confirmation",
        sender="nduwayofrank1@gmail.com",
        recipients=[email]
    )
    msg.body = (
        f"Dear {customer_name},\n\n"
        f"Thank you for making a reservation with us! We're happy to confirm the details of your booking:\n\n"
        f"Room: {room_num}\nCheck-in Date: {check_in_date}\nInitial Payment: {initial_payment}\n\n"
        f"Reservation ID: {reservation_id}\n\n"
        f"We look forward to welcoming you and ensuring you have a wonderful stay with us!\n\n"
        f"Best regards,\nThe Team"
    )
    try:
        mail.send(msg)
        flash("Confirmation email sent to the customer.", "success")
    except Exception as e:
        flash(f"Error sending confirmation email: {str(e)}", "danger")
    return redirect(url_for('reservations'))

@app.route('/update_reservation', methods=['POST'])
@restrict_access
def update_reservation():
    department = request.args.get('department', session.get('department', 'Unknown'))
    try:
        reservation_id = request.form['RESERVATIONS_ID']
        customer_name = request.form['NAMES']
        phone = request.form['PHONE']
        email = request.form['EMAIL']
        check_in_date = request.form['ARRIVAL_DATE']
        initial_payment = request.form['INITIAL_PAYMENT']
        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE reservations 
            SET NAMES = %s, PHONE = %s, EMAIL = %s, ARRIVAL_DATE = %s, INITIAL_PAYMENT = %s
            WHERE RESERVATIONS_ID = %s
        """, (customer_name, phone, email, check_in_date, initial_payment, reservation_id))
        mysql.connection.commit()
        cur.close()
        flash("Reservation updated successfully!", "success")
    except Exception as e:
        flash(f"Error updating reservation: {str(e)}", "danger")
        mysql.connection.rollback()
    return redirect(url_for('reservations'))

@app.route('/cancel_reservation/<string:reservations_id>', methods=['POST'])
@restrict_access
def cancel_reservation(reservations_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT ROOM_NUM, EMAIL, NAMES FROM reservations WHERE RESERVATIONS_ID = %s", (reservations_id,))
        reservation = cur.fetchone()
        if reservation:
            room_num, customer_email, customer_name = reservation
            cur.execute("DELETE FROM reservations WHERE RESERVATIONS_ID = %s", (reservations_id,))
            cur.execute("UPDATE room SET BOOKED = 'N' WHERE ROOM_NUM = %s", (room_num,))
            msg = Message(
                "Your Reservation has been Cancelled",
                sender="nduwayofrank1@gmail.com",
                recipients=[customer_email]
            )
            msg.body = (
                f"Dear {customer_name},\n\n"
                f"We regret to inform you that your reservation has been cancelled. "
                f"Your booking details were:\n\n"
                f"Room: {room_num}\n\n"
                f"Thank you for your understanding, and we hope to welcome you again in the future.\n\n"
                f"Best regards,\nThe Team"
            )
            try:
                mail.send(msg)
                flash("Cancellation email sent to the customer.", "success")
            except Exception as e:
                flash(f"Error sending cancellation email: {str(e)}", "danger")
        else:
            flash("Reservation not found.", "danger")
        mysql.connection.commit()
        flash("Reservation cancelled successfully", "success")
    except Exception as e:
        mysql.connection.rollback()
        flash(f"An error occurred while cancelling the reservation.", "danger")
    finally:
        cur.close()
    return redirect(url_for('reservations'))

@app.route('/book_reservation', methods=['POST'])
@restrict_access
def book_reservation():
    department = request.args.get('department', session.get('department', 'Unknown'))
    if request.method == 'POST':
        reservations_id = request.form.get('reservation_id')
        names = request.form['names']
        phone = request.form['phone']
        email = request.form['email']
        arrival_date = datetime.now().date()
        nationality = request.form['nationality']
        room_number = request.form['room_number']
        random_guest_id = generate_id()
        random_booking_id = generate_id()
        cur = mysql.connection.cursor()
        desired_check_out_date = request.form['Desired_check_out_date']
        initial_payment = request.form['initial_payment']
        cur.execute("SELECT ROOM_ID FROM room WHERE ROOM_NUM = %s", (room_number,))
        room_id = cur.fetchone()
        if room_id:
            room_id = room_id[0]
            cur.execute("UPDATE room SET BOOKED = 'Y' WHERE ROOM_NUM = %s", (room_number,))
            cur.execute(
                "INSERT INTO customers (CUSTOMER_ID, Names, Phone, Email, Nationality, checked_in) VALUES (%s, %s, %s, %s, %s, %s)",
                (random_guest_id, names, phone, email, nationality, "Y")
            )
            cur.execute(
                "INSERT INTO bookings (BOOKINGS_ID, CUSTOMER_ID, ROOM_ID, CHECK_IN_DATE, DESIRED_CHECK_OUT, initial_payment) VALUES (%s, %s, %s, %s, %s, %s)",
                (random_booking_id, random_guest_id, room_id, arrival_date, desired_check_out_date, initial_payment))
            cur.execute("DELETE FROM reservations WHERE RESERVATIONS_ID = %s", (reservations_id,))
            mysql.connection.commit()
            msg = Message(
                "Your Reservation has been Confirmed",
                sender="nduwayofrank1@gmail.com",
                recipients=[email]
            )
            msg.body = (
                f"Dear {names},\n\n"
                f"Thank you for booking with us! We are pleased to confirm your booking details:\n\n"
                f"Room Number: {room_number}\nCheck-in Date: {arrival_date}\nDesired Check-out Date: {desired_check_out_date}\n\n"
                f"Booking ID: {random_booking_id}\n\n"
                f"We are excited to welcome you and ensure you have a memorable stay with us.\n\n"
                f"Best regards,\nThe Team"
            )
            try:
                mail.send(msg)
                flash("Booking confirmed and email sent to the customer.", "success")
            except Exception as e:
                flash(f"Error sending booking confirmation email: {str(e)}", "danger")
            flash("Guest booked successfully!", "success")
        else:
            flash("Invalid room number!", "error")
        cur.close()
        return redirect(url_for('reservations'))

@app.route('/Add_service', methods=['POST'])
@restrict_access
def Add_service():
    department = request.args.get('department', session.get('department', 'Unknown'))
    flash("Service assigned to customer successfully", "success")
    customer_service_id = generate_id()
    customer_id = request.form['CUSTOMER_ID']
    service = request.form['Service']
    price = request.form['price']
    date = request.form['service_date']
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO customer_service (CUSTOMER_SERVICE_ID, CUSTOMER_ID, SERVICE, price, DATE) VALUES (%s, %s, %s, %s, %s)",
        (customer_service_id, customer_id, service, price, date)
    )
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('customer_service'))

@app.route('/customer_service')
@restrict_access
def customer_service():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("""
        SELECT 
            cs.CUSTOMER_SERVICE_ID, 
            c.Names AS customer_name, 
            cs.SERVICE, 
            cs.price, 
            cs.status,
            cs.DATE,
            cs.PAYED
        FROM customer_service cs
        JOIN customers c ON cs.CUSTOMER_ID = c.CUSTOMER_ID
        ORDER BY 
            CASE WHEN cs.status = 'P' THEN 0 ELSE 1 END,
            cs.CUSTOMER_SERVICE_ID DESC
    """)
    service_data = cur.fetchall()
    cur.execute("SELECT COUNT(*) FROM customer_service WHERE STATUS='P'")
    count = cur.fetchone()[0]
    today = datetime.now().date()
    cur.execute("SELECT COUNT(*) FROM customer_service WHERE DATE(DATE) = %s", (today,))
    count_today = cur.fetchone()[0]
    cur.close()
    return render_template('customer_service.html', 
                         service_data=service_data, 
                         time=today, 
                         count=count, 
                         count_today=count_today, 
                         department=department)

@app.route('/cancel_service/<string:service_id>', methods=['GET'])
@restrict_access
def cancel_service(service_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM customer_service WHERE CUSTOMER_SERVICE_ID = %s", (service_id,))
    flash("Service cancelled", "success")
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('customer_service'))

@app.route('/complete_service/<string:task_id>', methods=['GET'])
@restrict_access
def complete_service(task_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("UPDATE Customer_service SET STATUS = 'C' WHERE CUSTOMER_SERVICE_ID = %s", [task_id])
    mysql.connection.commit()
    cur.close()
    flash('Task marked as completed!', 'success')
    return redirect(url_for('customer_service'))

@app.route('/pay_service/<string:task_id>', methods=['GET'])
@restrict_access
def pay_service(task_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("UPDATE Customer_service SET PAYED = 'Y' WHERE CUSTOMER_SERVICE_ID = %s", [task_id])
    mysql.connection.commit()
    cur.close()
    flash('Service paid!', 'success')
    return redirect(url_for('customer_service'))

@app.route('/bill')
@restrict_access
def bill():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()

    query = """
        SELECT 
            bills.Bills_ID,
            customers.Names AS Customer_Name,
            bills.SERVICES,
            bills.TOTAL_PRICE,
            bills.PAYED,
            bills.DATE,
            bills.Days,
            room.ROOM_Num,
            room.PRICE,
            bills.initial_payment
        FROM 
            bills
        INNER JOIN 
            customers ON bills.CUSTOMER_ID = customers.CUSTOMER_ID
        INNER JOIN 
            room ON bills.ROOM_ID = room.ROOM_ID
        ORDER BY 
            bills.PAYED ASC, bills.Bills_ID DESC
    """

    today = datetime.now().date()
    cur.execute("SELECT COUNT(*) FROM bills WHERE PAYED='Y' and date=%s", (today,))
    paid = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM bills WHERE PAYED='N'")
    notpaid = cur.fetchone()[0]

    cur.execute(query)
    Bills = cur.fetchall()
    cur.close()

    return render_template('bill.html', Bills=Bills, paid=paid, notpaid=notpaid, time=today, department=department)


@app.route('/pay/<string:task_id>', methods=['GET'])
@restrict_access
def pay(task_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    cur.execute("SELECT CUSTOMER_ID FROM bills WHERE Bills_id = %s", (task_id,))
    result = cur.fetchone()[0]
    customer_id = result
    cur.execute("""
        UPDATE customer_service
        SET PAYED = 'Y'
        WHERE CUSTOMER_ID = %s AND PAYED = 'N'
    """, (customer_id,))
    cur.execute("UPDATE Customer_service SET STATUS = 'C' WHERE CUSTOMER_ID = %s", (customer_id,))
    cur.execute("UPDATE bills SET Payed = 'Y' WHERE Bills_id = %s", (task_id,))
    mysql.connection.commit()
    cur.close()
    flash('Paid successfully.', 'success')
    return redirect(url_for('bill'))

@app.route('/Stock')
@restrict_access
def stock_management():
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    
    # Order stock items by QUANTITY in ascending order
    cur.execute("SELECT * FROM Stock ORDER BY QUANTITY ASC")
    stock_items = cur.fetchall()

    # Count items with 0 quantity
    cur.execute("SELECT COUNT(*) FROM Stock WHERE QUANTITY < 1")
    empty_stock = cur.fetchone()[0]

    # Count items with quantity between 1 and 10
    cur.execute("SELECT COUNT(*) FROM Stock WHERE QUANTITY BETWEEN 1 AND 10")
    low = cur.fetchone()[0]

    cur.close()
    today = datetime.now().date()

    return render_template(
        'stockmanagment.html',
        Stock=stock_items,
        today=today,
        empty_stock=empty_stock,
        low=low,
        department=department
    )


@app.route('/add_item', methods=['POST'])
@restrict_access
def add_item():
    department = request.args.get('department', session.get('department', 'Unknown'))
    item_name = request.form['item_names']
    expiry_date = request.form['Expiry_date']
    try:
        quantity = int(request.form['quantity'])
        unit_price = float(request.form['unit_price'])
        if quantity < 0 or unit_price < 0:
            flash('Quantity and Unit Price must be non-negative.', 'danger')
            return redirect(url_for('stock_management'))
    except ValueError:
        flash('Quantity and Unit Price must be valid numbers.', 'danger')
        return redirect(url_for('stock_management'))
    if not item_name:
        flash('Please fill in all required fields.', 'danger')
        return redirect(url_for('stock_management'))
    random_item_id = generate_id()
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "INSERT INTO Stock (STOCK_ID, ITEM_NAME, QUANTITY, EXPIRY_DATE, UNIT_PRICE) VALUES (%s, %s, %s, %s, %s)",
            (random_item_id, item_name, quantity, expiry_date, unit_price)
        )
        mysql.connection.commit()
        flash('Item added successfully!', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        cur.close()
    return redirect(url_for('stock_management'))

@app.route('/edit_item/<string:item_id>', methods=['POST'])
@restrict_access
def edit_item(item_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    item_name = request.form['item_names']
    quantity = int(request.form['quantity'])
    expiry_date = request.form['Expiry_date']
    unit_price = float(request.form['unit_price'])
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "UPDATE Stock SET ITEM_NAME=%s, QUANTITY=%s, EXPIRY_DATE=%s, UNIT_PRICE=%s WHERE STOCK_ID=%s",
            (item_name, quantity, expiry_date, unit_price, item_id)
        )
        mysql.connection.commit()
        flash('Item updated successfully!', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        cur.close()
    return redirect(url_for('stock_management'))

@app.route('/delete_item/<string:item_id>')
@restrict_access
def delete_item(item_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    try:
        cur.execute("DELETE FROM Stock WHERE STOCK_ID=%s", (item_id,))
        mysql.connection.commit()
        flash('Item deleted successfully!', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        cur.close()
    return redirect(url_for('stock_management'))

@app.route('/add_quantity', methods=['POST'])
@restrict_access
def add_quantity():
    department = request.args.get('department', session.get('department', 'Unknown'))
    item_id = request.form['item_id']
    quantity = int(request.form['quantity'])
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "UPDATE Stock SET QUANTITY = QUANTITY + %s WHERE STOCK_ID = %s",
            (quantity, item_id)
        )
        mysql.connection.commit()
        flash('Quantity increased successfully!', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        cur.close()
    return redirect(url_for('stock_management'))

@app.route('/reduce_quantity', methods=['POST'])
@restrict_access
def reduce_quantity():
    department = request.args.get('department', session.get('department', 'Unknown'))
    item_id = request.form['item_id']
    quantity = int(request.form['quantity'])
    cur = mysql.connection.cursor()
    try:
        cur.execute(
            "UPDATE Stock SET QUANTITY = GREATEST(QUANTITY - %s, 0) WHERE STOCK_ID = %s",
            (quantity, item_id)
        )
        mysql.connection.commit()
        flash('Quantity reduced successfully!', 'success')
    except Exception as e:
        mysql.connection.rollback()
        flash(f'Error: {str(e)}', 'danger')
    finally:
        cur.close()
    return redirect(url_for('stock_management'))

@app.route("/logout")
@restrict_access
def logout():
    session.pop('username', None)
    session.pop('department', None)
    flash('You have been logged out', 'danger')
    return redirect(url_for('login'))


@app.route('/Add_worker', methods=['POST'])
@restrict_access
def Add_worker():
    department = request.args.get('department', session.get('department', 'Unknown'))
    worker_name = request.form.get('worker_name')
    phone = request.form.get('phone')
    salary = request.form.get('salary')
    email = request.form.get('email')
    dept_id = request.form.get('dept_id')

    # Basic form validation
    if not all([worker_name, phone, salary, email, dept_id]):
        flash('All fields are required.', 'danger')
        return redirect(url_for('booking_graph'))

    # Email format and DNS validation
    try:
        validate_email(email, check_deliverability=True)
        domain = email.split('@')[1]
        dns.resolver.resolve(domain, 'MX')
    except EmailNotValidError as e:
        flash(f'Invalid email address: {str(e)}', 'danger')
        return redirect(url_for('booking_graph'))
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers):
        flash('The email domain does not exist or cannot receive emails.', 'danger')
        return redirect(url_for('booking_graph'))

    # Check for duplicate email
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT EMAIL FROM workers WHERE EMAIL = %s", (email,))
        if cur.fetchone():
            flash('This email is already in use.', 'danger')
            cur.close()
            return redirect(url_for('booking_graph'))
    except Exception as e:
        flash(f'Error checking email: {str(e)}', 'danger')
        cur.close()
        return redirect(url_for('booking_graph'))

    # Insert into database only if email is valid
    try:
        random_id = generate_id()
        cur = mysql.connection.cursor()
        cur.execute(
            "INSERT INTO workers (WORKER_ID, NAME, PHONE, SALARY, EMAIL, department) VALUES (%s, %s, %s, %s, %s, %s)",
            (random_id, worker_name, phone, salary, email, dept_id)
        )
        mysql.connection.commit()
        flash("Worker added successfully!", "success")
    except Exception as e:
        mysql.connection.rollback()
        flash(f"Error adding worker: {str(e)}", 'danger')
    finally:
        cur.close()

    return redirect(url_for('booking_graph'))

@app.route('/edit_worker/<worker_id>', methods=['POST'])
@restrict_access
def edit_worker(worker_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    worker_name = request.form.get('worker_name')
    phone = request.form.get('phone')
    salary = request.form.get('salary')
    email = request.form.get('email')
    dept_id = request.form.get('dept_id')

    # Basic form validation
    if not all([worker_name, phone, salary, email, dept_id]):
        flash('All fields are required.', 'danger')
        return redirect(url_for('booking_graph'))

    # Email format and DNS validation
    try:
        validate_email(email, check_deliverability=True)
        domain = email.split('@')[1]
        dns.resolver.resolve(domain, 'MX')
    except EmailNotValidError as e:
        flash(f'Invalid email address: {str(e)}', 'danger')
        return redirect(url_for('booking_graph'))
    except (dns.resolver.NXDOMAIN, dns.resolver.NoAnswer, dns.resolver.NoNameservers):
        flash('The email domain does not exist or cannot receive emails.', 'danger')
        return redirect(url_for('booking_graph'))

    # Check for duplicate email (excluding current worker)
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT EMAIL FROM workers WHERE EMAIL = %s AND WORKER_ID != %s", (email, worker_id))
        if cur.fetchone():
            flash('This email is already in use by another worker.', 'danger')
            cur.close()
            return redirect(url_for('booking_graph'))
    except Exception as e:
        flash(f'Error checking email: {str(e)}', 'danger')
        cur.close()
        return redirect(url_for('booking_graph'))

    # Update database only if email is valid
    try:
        cur = mysql.connection.cursor()
        cur.execute("""
            UPDATE workers 
            SET NAME = %s, PHONE = %s, SALARY = %s, EMAIL = %s, department = %s 
            WHERE WORKER_ID = %s
        """, (worker_name, phone, salary, email, dept_id, worker_id))
        mysql.connection.commit()
        flash("Worker updated successfully!", "success")
    except Exception as e:
        mysql.connection.rollback()
        flash(f"Error updating worker: {str(e)}", 'danger')
    finally:
        cur.close()

    return redirect(url_for('booking_graph'))

@app.route('/delete_worker/<worker_id>', methods=['GET'])
@restrict_access
def delete_worker(worker_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    cur = mysql.connection.cursor()
    try:
        cur.execute("DELETE FROM workers WHERE WORKER_ID = %s", (worker_id,))
        mysql.connection.commit()
        flash("Worker deleted successfully!", "success")
    except Exception as e:
        mysql.connection.rollback()
        flash(f"Error deleting worker: {str(e)}", "danger")
    finally:
        cur.close()
    return redirect(url_for('booking_graph'))

@app.route('/toggle_cleaned/<string:room_id>')
@restrict_access
def toggle_cleaned(room_id):
    department = request.args.get('department', session.get('department', 'Unknown'))
    conn = mysql.connection.cursor()
    conn.execute("SELECT Cleaned FROM room WHERE ROOM_ID = %s", (room_id,))
    result = conn.fetchone()
    if result:
        new_status = 'N' if result[0] == 'Y' else 'Y'
        conn.execute("UPDATE room SET Cleaned = %s WHERE ROOM_ID = %s", (new_status, room_id))
        mysql.connection.commit()
    conn.close()
    return redirect(url_for('rooms'))

@app.route('/send_worker_email/<string:worker_id>', methods=['POST'])
def send_worker_email(worker_id):
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT EMAIL FROM workers WHERE WORKER_ID=%s", (worker_id,))
        email_result = cur.fetchone()
        cur.close()

        if not email_result:
            flash('Worker not found.', 'danger')
            return redirect(url_for('booking_graph'))

        recipient_email = email_result[0]  # Extract email from tuple


        subject = request.form.get('email_subject')
        message_body = request.form.get('email_message')

        # Validate inputs
        if not subject or not message_body:
            flash('Subject and message are required.', 'danger')
            return redirect(url_for('booking_graph'))

        # Basic input sanitization
        subject = subject.strip()[:255]  # Limit subject length
        message_body = message_body.strip()[:5000]  # Limit message length

        # Create and send the email
        msg = Message(subject=subject,
                      sender=app.config['MAIL_DEFAULT_SENDER'],  # Explicit sender
                      recipients=[recipient_email],
                      body=message_body)
        mail.send(msg)

        flash(f'Email sent successfully to {recipient_email}.', 'success')
    except Exception as e:
        flash(f'Failed to send email: {str(e)}', 'danger')
    finally:
        if 'cur' in locals() and cur:
            cur.close()

    return redirect(url_for('booking_graph'))


@app.route('/reset_worker_login/<string:email>', methods=['GET'])
def reset_worker_login(email):
    try:
        cur = mysql.connection.cursor()
        # Check if email exists in login table
        cur.execute("SELECT COUNT(*) FROM login WHERE Email = %s", (email,))
        email_count = cur.fetchone()[0]
        
        if email_count == 0:
            cur.close()
            flash(f'No login record found for {email}.', 'danger')
            return redirect(url_for('booking_graph'))
        
        # Delete the login record
        cur.execute("DELETE FROM login WHERE Email = %s", (email,))
        mysql.connection.commit()
        cur.close()
        flash('Login reset successfully. Worker can register again.', 'success')
    except Exception as e:
        cur.close()
        flash(f'Error resetting login: {str(e)}', 'danger')
    return redirect(url_for('booking_graph'))

if __name__ == "__main__":
    app.run(debug=True)