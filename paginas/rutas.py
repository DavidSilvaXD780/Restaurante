from flask import Blueprint, redirect, render_template, request, session, url_for, flash

from .decoradores import login_required, admin_required

paginas_bp = Blueprint('paginas', __name__)

@paginas_bp.route('/')
@login_required
def index():
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    # Obtener platos
    cursor.execute("SELECT id, nombre_plato as name, precio as price FROM platos")
    dishes = [dict(row) for row in cursor.fetchall()]
    
    # Obtener pedidos
    id_usuario = session.get('id_usuario')
    if session.get('rol') == 'admin':
        cursor.execute("""SELECT p.id, u.nombre as nombre, pl.nombre_plato as plato, 
                         p.cantidad FROM pedidos p 
                         JOIN usuarios u ON p.id_usuario = u.id 
                         JOIN platos pl ON p.id_plato = pl.id
                         ORDER BY p.id DESC""")
    else:
        cursor.execute("""SELECT p.id, u.nombre as nombre, p.id_usuario, pl.nombre_plato as plato, 
                         p.cantidad FROM pedidos p 
                         JOIN usuarios u ON p.id_usuario = u.id 
                         JOIN platos pl ON p.id_plato = pl.id
                         WHERE p.id_usuario = ? ORDER BY p.id DESC""", (id_usuario,))
    
    pedidos = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return render_template(
        'index.html',
        nombre=session.get('nombre'),
        rol=session.get('rol'),
        dishes=dishes,
        usuarios=pedidos
    )

@paginas_bp.route('/contacto')
@login_required
def contacto():
    return render_template('contacto.html')

@paginas_bp.route('/login', methods=['GET', 'POST'])
def login():
    from app import get_conexion_db
    import sqlite3
    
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
            return redirect(url_for('paginas.index'))
        else:
            flash('Nombre de usuario o contraseña incorrectos.', 'error')
    return render_template('login.html')

@paginas_bp.route('/platos', methods=['GET'])
@login_required
def platos():
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, nombre_plato as name, precio as price FROM platos")
    dishes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    edit_dish = None
    edit_id = request.args.get('edit')
    if edit_id and session.get('rol') == 'admin':
        conn = get_conexion_db()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre_plato as name, precio as price FROM platos WHERE id = ?", (edit_id,))
        result = cursor.fetchone()
        edit_dish = dict(result) if result else None
        cursor.close()
        conn.close()
    
    return render_template('platos.html', dishes=dishes, edit_dish=edit_dish)

@paginas_bp.route('/proveedores', methods=['GET'])
@login_required
def proveedores():
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    cursor.execute("""SELECT id, nombre, producto, precio FROM proveedores""")
    proveedores_list = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return render_template('proveedores.html', proveedores=proveedores_list)

@paginas_bp.route('/registrar', methods=['GET', 'POST'])
def registrar():
    from app import get_conexion_db
    import sqlite3
    
    if request.method == 'POST':
        nombre = request.form['nombre']
        password = request.form['password']
        if not nombre or not password:
            flash('Por favor completa todos los campos.', 'error')
            return render_template('registrar.html')
        conn = get_conexion_db()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO usuarios (nombre, password) VALUES (?, ?)", (nombre, password))
            conn.commit()
            flash('Usuario registrado exitosamente.', 'success')
            return redirect(url_for('paginas.login'))
        except sqlite3.IntegrityError:
            flash('El nombre de usuario ya existe. Por favor elige otro.', 'error')
        finally:
            conn.close()
    return render_template('registrar.html')

@paginas_bp.route('/logout')
def logout():
    session.clear()
    flash('Has cerrado sesión exitosamente.', 'success')
    return redirect(url_for('paginas.login'))

@paginas_bp.route('/servicio')
@login_required
def servicio():
    return render_template('servicio.html')

# ===== PEDIDOS =====
@paginas_bp.route('/guardar', methods=['POST'])
@login_required
def guardar():
    from app import get_conexion_db
    
    plato = request.form['plato']
    cantidad = int(request.form['cantidad'])
    
    if cantidad <= 0:
        flash('La cantidad debe ser mayor que cero.', 'danger')
        return redirect('/')
        
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    plato_data = cursor.execute("SELECT id FROM platos WHERE nombre_plato = ?", (plato,)).fetchone()
    
    if plato_data:
        id_plato = plato_data['id']
        id_usuario = session.get('id_usuario')
        
        if id_usuario:
            cursor.execute("INSERT INTO pedidos (id_usuario, id_plato, cantidad) VALUES (?, ?, ?)", 
                         (id_usuario, id_plato, cantidad))
            conn.commit()
            flash(f'Pedido registrado: {cantidad} {plato}(s)', 'success')
        else:
            flash('Error: Usuario no válido.', 'danger')
    else:
        flash('Error: Plato no encontrado.', 'danger')
    
    cursor.close()
    conn.close()
    return redirect('/')

@paginas_bp.route('/editarPedido/<int:pedido_id>', methods=['GET', 'POST'])
@login_required
def editar_pedido(pedido_id):
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    cursor.execute("""SELECT p.id, u.nombre as nombre_usuario, pl.nombre_plato as plato, 
                     p.cantidad, p.id_usuario FROM pedidos p 
                     JOIN usuarios u ON p.id_usuario = u.id 
                     JOIN platos pl ON p.id_plato = pl.id
                     WHERE p.id = ?""", (pedido_id,))
    result = cursor.fetchone()
    order = dict(result) if result else None
    
    if not order:
        flash('Pedido no encontrado.', 'error')
        conn.close()
        return redirect('/')
    
    id_usuario = session.get('id_usuario')
    if session.get('rol') != 'admin' and order['id_usuario'] != id_usuario:
        flash('No tienes permiso para editar este pedido.', 'error')
        conn.close()
        return redirect('/')
    
    if request.method == 'POST':
        plato = request.form.get('plato')
        cantidad = request.form.get('cantidad')
        
        if not plato or not cantidad:
            flash('Por favor completa todos los campos.', 'error')
        else:
            try:
                cantidad = int(cantidad)
                if cantidad <= 0:
                    flash('La cantidad debe ser mayor que cero.', 'error')
                else:
                    plato_data = cursor.execute("SELECT id FROM platos WHERE nombre_plato = ?", (plato,)).fetchone()
                    if plato_data:
                        id_plato = dict(plato_data)['id']
                        cursor.execute("UPDATE pedidos SET id_plato = ?, cantidad = ? WHERE id = ?", 
                                     (id_plato, cantidad, pedido_id))
                        conn.commit()
                        flash('Pedido actualizado exitosamente.', 'success')
                        conn.close()
                        return redirect('/')
                    else:
                        flash('Plato no encontrado.', 'error')
            except ValueError:
                flash('La cantidad debe ser un número válido.', 'error')
    
    cursor.execute("SELECT id, nombre_plato as name, precio as price FROM platos")
    dishes = [dict(row) for row in cursor.fetchall()]
    conn.close()
    
    return render_template('editarPedido.html', order=order, dishes=dishes)

@paginas_bp.route('/eliminarPedido/<int:pedido_id>')
@login_required
def eliminar_pedido(pedido_id):
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id_usuario FROM pedidos WHERE id = ?", (pedido_id,))
    pedido = cursor.fetchone()
    
    if not pedido:
        flash('Pedido no encontrado.', 'error')
        conn.close()
        return redirect('/')
    
    pedido_dict = dict(pedido)
    id_usuario = session.get('id_usuario')
    
    if session.get('rol') != 'admin' and pedido_dict['id_usuario'] != id_usuario:
        flash('No tienes permiso para eliminar este pedido.', 'error')
        conn.close()
        return redirect('/')
    
    cursor.execute("DELETE FROM pedidos WHERE id = ?", (pedido_id,))
    conn.commit()
    conn.close()
    
    flash('Pedido eliminado exitosamente.', 'success')
    return redirect('/')

@paginas_bp.route('/eliminar/<int:pedido_id>')
@login_required
def eliminar(pedido_id):
    return eliminar_pedido(pedido_id)

# ===== PLATOS =====
@paginas_bp.route('/crearPlato', methods=['POST'])
@admin_required
@login_required
def crear_plato():
    from app import get_conexion_db
    
    nombre_plato = request.form.get('nombre_plato')
    precio = request.form.get('precio')
    
    if not nombre_plato or not precio:
        flash('Por favor completa todos los campos.', 'error')
        return redirect(url_for('paginas.platos'))
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("INSERT INTO platos (nombre_plato, precio) VALUES (?, ?)", 
                     (nombre_plato, int(precio)))
        conn.commit()
        flash('Plato creado exitosamente.', 'success')
    except Exception as e:
        flash(f'Error al crear el plato: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('paginas.platos'))

@paginas_bp.route('/editarPlato/<int:plato_id>', methods=['POST'])
@admin_required
@login_required
def editar_plato(plato_id):
    from app import get_conexion_db
    
    nombre_plato = request.form.get('nombre_plato')
    precio = request.form.get('precio')
    
    if not nombre_plato or not precio:
        flash('Por favor completa todos los campos.', 'error')
        return redirect(url_for('paginas.platos'))
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("UPDATE platos SET nombre_plato = ?, precio = ? WHERE id = ?", 
                     (nombre_plato, int(precio), plato_id))
        conn.commit()
        flash('Plato actualizado exitosamente.', 'success')
    except Exception as e:
        flash(f'Error al actualizar el plato: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('paginas.platos'))

@paginas_bp.route('/eliminarPlato/<int:plato_id>')
@admin_required
@login_required
def eliminar_plato(plato_id):
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM platos WHERE id = ?", (plato_id,))
        conn.commit()
        flash('Plato eliminado exitosamente.', 'success')
    except Exception as e:
        flash(f'Error al eliminar el plato: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('paginas.platos'))

# ===== PROVEEDORES =====
@paginas_bp.route('/guardarProveedor', methods=['POST'])
@admin_required
@login_required
def guardar_proveedor():
    from app import get_conexion_db
    
    nombre = request.form.get('nombre_proveedor')
    producto = request.form.get('producto')
    precio = request.form.get('precio')
    
    if not nombre or not producto or not precio:
        flash('Por favor completa todos los campos.', 'error')
        return redirect(url_for('paginas.proveedores'))
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT id FROM platos WHERE nombre_plato = ?", (producto,))
        plato = cursor.fetchone()
        if not plato:
            flash('El producto seleccionado no existe.', 'error')
            return redirect(url_for('paginas.proveedores'))
        
        id_plato = dict(plato)['id']
        cursor.execute("INSERT INTO proveedores (nombre, producto, precio, id_plato) VALUES (?, ?, ?, ?)", 
                     (nombre, producto, int(precio), id_plato))
        conn.commit()
        flash('Proveedor registrado exitosamente.', 'success')
    except Exception as e:
        flash(f'Error al registrar el proveedor: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('paginas.proveedores'))

@paginas_bp.route('/editarProveedor/<int:proveedor_id>', methods=['GET', 'POST'])
@admin_required
@login_required
def editar_proveedor(proveedor_id):
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    cursor.execute("SELECT id, nombre, producto, precio FROM proveedores WHERE id = ?", (proveedor_id,))
    result = cursor.fetchone()
    proveedor_dict = dict(result) if result else None
    
    if not proveedor_dict:
        flash('Proveedor no encontrado.', 'error')
        conn.close()
        return redirect(url_for('paginas.proveedores'))
    
    if request.method == 'POST':
        nombre = request.form.get('nombre_proveedor')
        producto = request.form.get('producto')
        precio = request.form.get('precio_proveedor')
        
        if not nombre or not producto or not precio:
            flash('Por favor completa todos los campos.', 'error')
        else:
            try:
                precio_int = int(precio)
                plato_data = cursor.execute("SELECT id FROM platos WHERE nombre_plato = ?", (producto,)).fetchone()
                if plato_data:
                    id_plato = dict(plato_data)['id']
                    cursor.execute("UPDATE proveedores SET nombre = ?, producto = ?, precio = ?, id_plato = ? WHERE id = ?", 
                                 (nombre, producto, precio_int, id_plato, proveedor_id))
                    conn.commit()
                    flash('Proveedor actualizado exitosamente.', 'success')
                    conn.close()
                    return redirect(url_for('paginas.proveedores'))
                else:
                    flash('El producto seleccionado no existe.', 'error')
            except ValueError:
                flash('El precio debe ser un número válido.', 'error')
    
    conn.close()
    return render_template('editarProveedor.html', proveedores=proveedor_dict)

@paginas_bp.route('/eliminarProveedor/<int:proveedor_id>')
@admin_required
@login_required
def eliminar_proveedor(proveedor_id):
    from app import get_conexion_db
    
    conn = get_conexion_db()
    cursor = conn.cursor()
    
    try:
        cursor.execute("DELETE FROM proveedores WHERE id = ?", (proveedor_id,))
        conn.commit()
        flash('Proveedor eliminado exitosamente.', 'success')
    except Exception as e:
        flash(f'Error al eliminar el proveedor: {str(e)}', 'error')
    finally:
        conn.close()
    
    return redirect(url_for('paginas.proveedores'))


