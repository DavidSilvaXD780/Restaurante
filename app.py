from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from functools import wraps
from paginas.rutas import paginas_bp

app = Flask(__name__)
app.register_blueprint(paginas_bp)
app.secret_key = 'a4f8b23c9d67e92b7f1e3a3d8e2c1b9a'

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'nombre' not in session:
            flash('Debes iniciar sesión para acceder a esta página.', 'error')
            return redirect(url_for('paginas.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'rol' not in session or session['rol'] != 'admin':
            flash('No tienes permisos para acceder a esta página.', 'error')
            return redirect(url_for('paginas.index'))
        return f(*args, **kwargs)
    return decorated_function

def get_conexion_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_conexion_db()
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            rol TEXT default 'usuario',
            cantidad INTEGER NOT NULL DEFAULT 0
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS proveedores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            producto TEXT NOT NULL,
            precio INTEGER NOT NULL,
            id_plato INTEGER NOT NULL,
            FOREIGN KEY (id_plato) REFERENCES platos(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS platos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre_plato TEXT UNIQUE NOT NULL,
            precio INTEGER NOT NULL,
            id_usuario INTEGER NOT NULL,
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id)
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS pedidos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_usuario INTEGER NOT NULL,
            id_plato INTEGER NOT NULL,
            cantidad INTEGER NOT NULL,
            fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (id_usuario) REFERENCES usuarios(id),
            FOREIGN KEY (id_plato) REFERENCES platos(id)
        )
    ''')
    cursor.execute('''SELECT COUNT(*) FROM usuarios''')
    if cursor.fetchone()[0] == 0:
        cursor.execute('''
        INSERT INTO platos (nombre_plato, precio) VALUES 
        ("Tamal", 12000),
        ("Ajiaco", 18000),
        ("Sancocho", 16000),
        ("Bandeja Paisa", 25000),
        ("Arroz con Pollo", 14000),
        ("Chuleta Valluna", 19000),
        ("Chuleta a la Plancha", 18000),
        ("Bandeja con Pollo", 17000),
        ("Hamburguesa", 15000),
        ("Salchipapa", 12000);
        ''')

    cursor.execute("SELECT * FROM usuarios WHERE nombre = ?", ('admin',))
    if cursor.fetchone() is None:
        cursor.execute("INSERT INTO usuarios (nombre, password, rol) VALUES (?, ?, ?)", ('admin', '1234', 'admin'))
    conn.commit()
    conn.close()

#DECORADORES
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'nombre' not in session:
            flash('Debes iniciar sesión para acceder a esta página.', 'error')
            return redirect(url_for('paginas.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'rol' not in session or session['rol'] != 'admin':
            flash('No tienes permisos para acceder a esta página.', 'error')
            return redirect(url_for('paginas.index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/registar', methods=['GET', 'POST'])
def registrar():
    if request.method == 'POST':
        nombre = request.form['nombre']
        password = request.form['password']
        if not nombre or not password:
            flash('Por favor completa todos los campos.', 'error')
            return render_template('registrar')
        conn = get_conexion_db()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO usuarios (nombre, password) VALUES (?, ?)", (nombre, password))
            conn.commit()
            flash('Usuario registrado exitosamente.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('El nombre de usuario ya existe. Por favor elige otro.', 'error')
        finally:
            conn.close()
    return render_template('registrar')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nombre = request.form['nombre']
        password = request.form['password']
        conn = get_conexion_db()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM usuarios WHERE nombre = ? AND password = ?", (nombre, password))
        usuario = cursor.fetchone()
        conn.close()
        if usuario:
            session['id_usuario'] = usuario['id']
            session['nombre'] = usuario['nombre']
            session['rol'] = usuario['rol']
            flash('Inicio de sesión exitoso.', 'success')
            return redirect(url_for('index.html'))
        else:
            flash('Nombre de usuario o contraseña incorrectos.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('Has cerrado sesión exitosamente.', 'success')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)