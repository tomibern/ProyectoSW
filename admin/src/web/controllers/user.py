from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.board import User
from src.core.board.user import UserRegistration
from src.core.board.role import RoleEnum

bp = Blueprint('user', __name__, url_prefix='/user')

# Constantes para evitar duplicación
REGISTER_TEMPLATE = 'user/register.html'
EDIT_TEMPLATE = 'user/edit.html'
USER_LIST_ROUTE = 'user.user'
USER_NOT_FOUND_MSG = 'Usuario no encontrado'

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
        return redirect(url_for(USER_LIST_ROUTE))
        
    except ValueError as e:
        # Manejar errores de validación (como email ya existente)
        return render_template(REGISTER_TEMPLATE, error=str(e))
    except Exception as e:
        # Manejar otros errores
        return render_template(REGISTER_TEMPLATE, error=f"Error al registrar usuario {str(e)}")

@bp.route('/edit/<int:user_id>', methods=['GET'])
def user_edit(user_id):
    """
    Muestra el formulario de edición de usuario.
    """
    try:
        user = User.find_by_id(user_id)
        if not user:
            flash(USER_NOT_FOUND_MSG, 'error')
            return redirect(url_for(USER_LIST_ROUTE))
        
        return render_template(EDIT_TEMPLATE, user=user)
    except Exception as e:
        flash(f'Error al cargar usuario: {str(e)}', 'error')
        return redirect(url_for(USER_LIST_ROUTE))

@bp.route('/update/<int:user_id>', methods=['POST'])
def user_update(user_id):
    """
    Actualiza los datos de un usuario.
    """
    try:
        user = User.find_by_id(user_id)
        if not user:
            flash(USER_NOT_FOUND_MSG, 'error')
            return redirect(url_for(USER_LIST_ROUTE))
        
        # Obtener datos del formulario
        email = request.form.get('email')
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        password = request.form.get('password')
        active = request.form.get('active') == 'on'
        
        # Validar email único (solo si cambió)
        if email != user.email and User.exists_by_email(email):
            flash('El email ya está en uso por otro usuario', 'error')
            return render_template(EDIT_TEMPLATE, user=user)
        
        # Preparar datos para actualizar
        update_data = {
            'email': email,
            'name': nombre,
            'lastname': apellido,
            'active': active
        }
        
        # Solo actualizar contraseña si se proporcionó una nueva
        if password and password.strip():
            update_data['password'] = password
        
        # Actualizar usuario
        user.update(**update_data)
        
        flash('Usuario actualizado exitosamente', 'success')
        return redirect(url_for(USER_LIST_ROUTE))
        
    except ValueError as e:
        flash(str(e), 'error')
        return render_template(EDIT_TEMPLATE, user=user)
    except Exception as e:
        flash(f'Error al actualizar usuario: {str(e)}', 'error')
        return render_template(EDIT_TEMPLATE, user=user)

@bp.route('/delete/<int:user_id>', methods=['POST'])
def user_delete(user_id):
    """
    Elimina un usuario por su ID.
    """
    try:
        if User.delete_by_id(user_id):
            flash('Usuario eliminado exitosamente', 'success')
        else:
            flash(USER_NOT_FOUND_MSG, 'error')
    except Exception as e:
        flash(f'Error al eliminar usuario: {str(e)}', 'error')
    
    return redirect(url_for(USER_LIST_ROUTE))



@bp.route('/is_admin/<int:user_id>')
def user_is_admin(user_id):
        """
        Consulta si el usuario es administrador del sistema.
        """
        user = User.find_by_id(user_id)
        if not user:
            flash('Usuario no encontrado', 'error')
            return redirect(url_for(USER_LIST_ROUTE))
        es_admin = user.is_system_admin()
        return render_template('user/is_admin.html', user=user, es_admin=es_admin)


@bp.route('/perfil')
def perfil():
    return render_template('')

