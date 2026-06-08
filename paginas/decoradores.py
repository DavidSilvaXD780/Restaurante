from flask import session, redirect, url_for, flash
from functools import wraps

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