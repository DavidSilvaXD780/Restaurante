from flask import Blueprint, render_template

from app import login_required

paginas_bp = Blueprint('paginas', __name__)

@paginas_bp.route('/')
@login_required
def index():
    return render_template(
        'index.html',
        nombre='David',
        rol='Administrador'
    )

@paginas_bp.route('/contacto')
def contacto():
    return render_template(
        'contacto.html'
    )

@paginas_bp.route('/editarPedido')
def editar_pedido():
    return render_template(
        'editar_pedido.html'
    )

@paginas_bp.route('/editarProveedor')
def editar_proveedor():
    return render_template(
        'editar_proveedor.html'
    )

@paginas_bp.route('/login')
def login():
    return render_template(
        'login.html'
    )

@paginas_bp.route('/platos')
def platos():
    return render_template(
        'platos.html'
    )

@paginas_bp.route('/proveedores')
def proveedores():
    return render_template(
        'proveedores.html'
    )

@paginas_bp.route('/registrar')
def registrar():
    return render_template(
        'registrar.html'
    )

@paginas_bp.route('/servicio')
def servicio():
    return render_template(
        'servicio.html'
    )
