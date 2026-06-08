from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
from functools import wraps
from paginas.rutas import paginas_bp
from paginas.decoradores import login_required, admin_required

app = Flask(__name__)
app.register_blueprint(paginas_bp)
app.secret_key = 'a4f8b23c9d67e92b7f1e3a3d8e2c1b9a'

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
            precio INTEGER NOT NULL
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


if __name__ == '__main__':
    init_db()
    app.run(debug=True)