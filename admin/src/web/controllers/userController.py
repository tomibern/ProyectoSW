from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.board import User
from src.core.board.user import UserRegistration
from src.core.board.role import RoleEnum

bp = Blueprint('user', __name__, url_prefix='/user')

# Constante para evitar duplicación
REGISTER_TEMPLATE = 'user/register.html'

@bp.route('/list')
def user():
    """Lista todos los usuarios del sistema."""
    try:
        users = User.get_all()
        return render_template('user/list.html', users=users)
    except Exception as e:
        flash(f'Error al cargar usuarios: {str(e)}', 'error')
        return render_template('user/list.html', users=[])

@bp.route('/register', methods=['GET'])
def user_register():
    """
    Muestra el formulario de registro de usuario.
    """
    return render_template(REGISTER_TEMPLATE)

@bp.route('/add', methods=['POST'])
def user_add():
    """
    Procesa el formulario de registro de usuario.
    """
    try:
        # Obtener datos del formulario
        email = request.form.get('email')
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        password = request.form.get('password')
        
        # Validar que todos los campos estén presentes
        if not all([email, nombre, apellido, password]):
            return render_template(REGISTER_TEMPLATE, error="Todos los campos son obligatorios")
        
        # Crear objeto UserRegistration
        user_data = UserRegistration()
        user_data.email = email
        user_data.name = nombre
        user_data.lastaname = apellido
        user_data.password = password
        
        # Crear usuario con rol por defecto
        User.from_registration(user_data, RoleEnum.PUBLIC_USER)
        
        # Redireccionar con mensaje de éxito
        flash('Usuario registrado exitosamente', 'success')
        return redirect(url_for('user.user_register'))
        
    except ValueError as e:
        # Manejar errores de validación (como email ya existente)
        return render_template(REGISTER_TEMPLATE, error=str(e))
    except Exception as e:
        # Manejar otros errores
        return render_template(REGISTER_TEMPLATE, error=f"Error al registrar usuario {str(e)}")