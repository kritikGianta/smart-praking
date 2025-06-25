from flask import Flask, render_template, request, redirect, session, url_for, flash
from flask_mysqldb import MySQL
from datetime import datetime, date
import MySQLdb.cursors

# ✅ Initialize Flask app
app = Flask(__name__)
app.secret_key = 'your_secret_key'

# ✅ Configure MySQL
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'kritik6979@'
app.config['MYSQL_DB'] = 'smart_parking'

mysql = MySQL(app)

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    msg = ''
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
        cur.execute("SELECT * FROM users WHERE email=%s AND password=%s", (email, password))
        user = cur.fetchone()
        if user:
            session['user_id'] = user['id']
            session['name'] = user['name']
            flash('Login successful!', 'success')
            return redirect('/dashboard')
        else:
            flash('Invalid email or password!', 'danger')

    return render_template('login.html', msg=msg)

@app.route('/register', methods=['GET', 'POST'])
def register():
    msg = ''
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        cur = mysql.connection.cursor()
        try:
            cur.execute("INSERT INTO users(name, email, password) VALUES(%s, %s, %s)", (name, email, password))
            mysql.connection.commit()
            flash('Registration successful! Please login.', 'success')
        except:
            flash('Email already exists. Try logging in.', 'warning')

        return redirect('/login')
    return render_template('register.html', msg=msg)

@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)

    from datetime import datetime

    date = request.form.get('date') if request.method == 'POST' else datetime.today().strftime('%Y-%m-%d')
    entry_time = request.form.get('entry_time') if request.method == 'POST' else datetime.now().strftime('%H:%M')
    exit_time = request.form.get('exit_time') if request.method == 'POST' else '23:59'
    lot_filter = request.form.get('lot_filter') if request.method == 'POST' else ''

    lot_query = ""
    params = [date, entry_time, entry_time, exit_time, exit_time]

    if lot_filter:
        lot_query = "AND pl.location = %s"
        params.append(lot_filter)

    cur.execute(f"""
        SELECT ps.id, pl.location, ps.slot_number FROM parking_slots ps 
        JOIN parking_lots pl ON ps.lot_id = pl.id
        WHERE ps.id NOT IN (
            SELECT slot_id FROM reservations 
            WHERE date = %s AND status = 'Active' AND (
                (%s >= time_slot AND %s < exit_time) OR
                (time_slot >= %s AND time_slot < %s)
            )
        )
        {lot_query}
    """, params)

    slots = cur.fetchall()

    # Get all lot names
    cur.execute("SELECT DISTINCT location FROM parking_lots")
    lots = [row['location'] for row in cur.fetchall()]

    return render_template(
        "dashboard.html",
        slots=slots,
        selected_date=date,
        selected_time=entry_time,
        selected_exit_time=exit_time,
        lots=lots,
        selected_lot=lot_filter
    )



@app.route('/reserve/<int:slot_id>', methods=['POST'])
def reserve(slot_id):
    date = request.form['date']
    time_slot = request.form['entry_time']  # 👈 new name
    exit_time = request.form['exit_time']
    user_id = session['user_id']
    cur = mysql.connection.cursor()

    # Conflict Check (if overlaps with existing booking)
    cur.execute("""
        SELECT * FROM reservations 
        WHERE slot_id=%s AND date=%s AND status='Active'
        AND (
            (%s >= time_slot AND %s < exit_time) OR
            (time_slot >= %s AND time_slot < %s)
        )
    """, (slot_id, date, time_slot, time_slot, time_slot, exit_time))

    if cur.fetchone():
        flash("Selected slot is not available for that time range.", "danger")
        return redirect('/dashboard')

    cur.execute("""
        INSERT INTO reservations (user_id, slot_id, date, time_slot, exit_time) 
        VALUES (%s, %s, %s, %s, %s)
    """, (user_id, slot_id, date, time_slot, exit_time))
    mysql.connection.commit()
    flash("Reservation confirmed!", "success")
    return redirect('/reservations')


@app.route('/reservations')
def reservations():
    user_id = session['user_id']
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("""
        SELECT r.id, pl.location, ps.slot_number, r.date, r.time_slot, r.status 
        FROM reservations r
        JOIN parking_slots ps ON r.slot_id = ps.id
        JOIN parking_lots pl ON ps.lot_id = pl.id
        WHERE r.user_id = %s ORDER BY r.date DESC
    """, [user_id])
    records = cur.fetchall()

    # 👇 Add this line to pass today's date as selected_date
    today = date.today()
    return render_template('reservations.html', reservations=records, selected_date=today)


@app.route('/cancel/<int:res_id>')
def cancel(res_id):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE reservations SET status='Cancelled' WHERE id=%s", [res_id])
    mysql.connection.commit()
    return redirect('/reservations')
@app.route('/reserve_confirm/<int:slot_id>', methods=['POST'])
def reserve_confirm(slot_id):
    date = request.form['date']
    time_slot = request.form['time_slot']
    
    cur = mysql.connection.cursor(MySQLdb.cursors.DictCursor)
    cur.execute("""
        SELECT ps.id, pl.location, ps.slot_number
        FROM parking_slots ps
        JOIN parking_lots pl ON ps.lot_id = pl.id
        WHERE ps.id = %s
    """, [slot_id])
    slot = cur.fetchone()

    return render_template('reserve.html', slot=slot, date=date, time_slot=time_slot)
@app.route('/logout')
def logout():
    session.clear()
    flash("You’ve been logged out successfully.", "info")
    return redirect('/login')
if __name__ == "__main__":
    app.run(debug=True)
