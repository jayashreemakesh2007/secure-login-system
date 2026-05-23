from flask import Flask, render_template, request, redirect, session
from flask_bcrypt import Bcrypt
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

bcrypt = Bcrypt(app)

# Create database table
conn = sqlite3.connect("users.db")
c = conn.cursor()

c.execute("""
CREATE TABLE IF NOT EXISTS users(
id INTEGER PRIMARY KEY AUTOINCREMENT,
username TEXT UNIQUE,
password TEXT
)
""")

conn.commit()
conn.close()

# Register
@app.route('/register', methods=['GET','POST'])
def register():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        hashed = bcrypt.generate_password_hash(password).decode('utf-8')

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        try:
            c.execute(
                "INSERT INTO users(username,password) VALUES(?,?)",
                (username, hashed)
            )

            conn.commit()

        except:
            return "Username already exists"

        conn.close()

        return redirect('/login')

    return render_template('register.html')


# Login
@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect("users.db")
        c = conn.cursor()

        c.execute(
            "SELECT password FROM users WHERE username=?",
            (username,)
        )

        user = c.fetchone()

        conn.close()

        if user and bcrypt.check_password_hash(user[0], password):

            session['user'] = username
            return redirect('/home')

        return "Invalid Username or Password"

    return render_template('login.html')


@app.route('/home')
def home():

    if 'user' in session:
        return render_template('home.html',
                               username=session['user'])

    return redirect('/login')


@app.route('/logout')
def logout():

    session.pop('user', None)
    return redirect('/login')


if __name__ == '__main__':
    app.run(debug=True)