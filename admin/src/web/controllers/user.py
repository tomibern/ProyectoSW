from os import fstat
from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from src.core.board import User
from src.core.board.user import UserRegistration
from src.core.board.role import RoleEnum
from src.core.board.permissions import PermissionEnum
from src.web.handlers.auth import login_required, check
from src.web.handlers.maintenance import maintenance_required
from flask import current_app
from src.core.board.local_user import LocalUser
bp = Blueprint('user', __name__, url_prefix='/user')

# Constantes para evitar duplicación
CREATE_USER_TEMPLATE = 'user/create.html'
REGISTER_TEMPLATE = 'user/register.html'
EDIT_TEMPLATE = 'user/edit.html'
USER_LIST_ROUTE = 'user.user'
USER_NOT_FOUND_MSG = 'Usuario no encontrado'
REQUIRED_FIELDS_MSG = 'Todos los campos son obligatorios'

@bp.route('/list')
@login_required
@check(PermissionEnum.USER_INDEX.value)
def user():
    """
    Lista usuarios con búsqueda, filtro, orden y paginación para el template list.html.
    Parámetros por query string:
      - email: filtra por email (contiene)
      - activo: 'si'|'no' (filtra por estado activo)
      - rol: valor del rol (filtra por rol)
      - orden: 'fecha_creacion_asc'|'fecha_creacion_desc'
      - page: número de página (1 por defecto)
    """
    try:
        from src.core.database import db
        from src.core.board.role import Role
        # Obtener filtros de la query string
        email = request.args.get('email', '').strip()
        activo = request.args.get('activo', '').strip().lower()
        rol = request.args.get('rol', '').strip()
        orden = request.args.get('orden', 'fecha_creacion_desc').lower()
        page = request.args.get('page', 1, type=int)
        per_page = 25

        # Construir consulta dinámica
        query = db.session.query(User)
        if email:
            query = query.filter(User.email.ilike(f"%{email}%"))
        if activo == 'si':
            query = query.filter(User.active.is_(True))
        elif activo == 'no':
            query = query.filter(User.active.is_(False))
        if rol:
            query = query.join(User.role).filter(Role.name == rol)
        if orden == 'fecha_creacion_asc':
            query = query.order_by(User.fecha_creacion.asc())
        else:
            query = query.order_by(User.fecha_creacion.desc())

        # paginación manual
        total = query.count()
        users = query.offset((page-1)*per_page).limit(per_page).all()
        class Pagination:
            def __init__(self, page, per_page, total, items):
                self.page = page
                self.per_page = per_page
                self.total = total
                self.items = items
                self.pages = (total // per_page) + (1 if total % per_page else 0)
        pagination = Pagination(page, per_page, total, users)

        # Para los selects de filtro
        roles = _get_roles_for_template()

        # Construir argumentos para paginación (sin la clave 'page')
        pagination_args = request.args.to_dict()
        if 'page' in pagination_args:
            pagination_args.pop('page')

        return render_template(
            'user/list.html',
            users=users,
            pagination=pagination,
            email=email,
            activo=activo,
            rol=rol,
            orden=orden,
            roles=roles,
            pagination_args=pagination_args
        )
    except Exception as e:
        flash(f'Error al cargar usuarios: {str(e)}', 'error')
        return render_template('user/list.html', users=[], pagination=None, roles=_get_roles_for_template())

@bp.route('/create', methods=['GET'])
@login_required
@check(PermissionEnum.USER_NEW)
def user_create():
    """
    Muestra el formulario de creación de usuario (solo para admins).
    """
    # Obtener todos los roles disponibles para el select
    roles = _get_roles_for_template()
    return render_template(CREATE_USER_TEMPLATE, roles=roles)

@bp.route('/add', methods=['POST'])
@login_required
@check(PermissionEnum.USER_NEW)
def user_add():
    """
    Procesa el formulario de creación de usuario (solo para admins).
    """
    try:
        # Obtener datos del formulario
        data = _get_form_data(include_role=True)
        
        # Validar que todos los campos estén presentes
        validation_error = _validate_basic_fields(data, ['email', 'nombre', 'apellido', 'password', 'role'])
        if validation_error:
            return _handle_user_creation_error(CREATE_USER_TEMPLATE, ValueError(validation_error), roles=_get_roles_for_template())
        
        # Validar que el rol sea válido
        try:
            role_enum = RoleEnum(data['role'])
        except ValueError:
            return _handle_user_creation_error(CREATE_USER_TEMPLATE, ValueError("Rol seleccionado no válido"), roles=_get_roles_for_template())
        
        # Crear objeto UserRegistration
        user_data = _create_user_registration(data['email'], data['nombre'], data['apellido'], data['password'])
        
        # Crear usuario con rol seleccionado
        LocalUser.create_user_with_password(user_data, role_enum)
        
        # Redireccionar con mensaje de éxito
        flash('Usuario creado exitosamente', 'success')
        return redirect(url_for(USER_LIST_ROUTE))
        
    except ValueError as e:
        # Manejar errores de validación (como email ya existente)
        return _handle_user_creation_error(CREATE_USER_TEMPLATE, e, roles=_get_roles_for_template())
    except Exception as e:
        # Manejar otros errores
        return _handle_user_creation_error(CREATE_USER_TEMPLATE, e, roles=_get_roles_for_template())

@bp.route('/register', methods=['GET'])
def user_register():
    """
    Muestra el formulario de registro público.
    """
    return render_template(REGISTER_TEMPLATE)

@bp.route('/register', methods=['POST'])
def user_register_post():
    """
    Procesa el formulario de registro público.
    """
    try:
        # Obtener datos del formulario
        data = _get_form_data(include_confirm_password=True)
        
        # Validar que todos los campos estén presentes
        validation_error = _validate_basic_fields(data, ['email', 'nombre', 'apellido', 'password', 'confirm_password'])
        if validation_error:
            return render_template(REGISTER_TEMPLATE, error=validation_error)
        
        # Validar que las contraseñas coincidan
        if data['password'] != data['confirm_password']:
            return render_template(REGISTER_TEMPLATE, error="Las contraseñas no coinciden")
        
        # Crear objeto UserRegistration
        user_data = _create_user_registration(data['email'], data['nombre'], data['apellido'], data['password'])
        
        # Crear usuario con rol público por defecto
        LocalUser.create_user_with_password(user_data, RoleEnum.PUBLIC_USER)
        
        # Redireccionar con mensaje de éxito
        flash('Registro exitoso. Ya puedes iniciar sesión', 'success')
        return redirect(url_for('auth.login'))
        
    except ValueError as e:
        # Manejar errores de validación (como email ya existente)
        return render_template(REGISTER_TEMPLATE, error=str(e))
    except Exception as e:
        # Manejar otros errores
        return render_template(REGISTER_TEMPLATE, error=f"Error al registrar usuario: {str(e)}")

@bp.route('/edit/<int:user_id>', methods=['GET'])
@login_required
@maintenance_required
@check(PermissionEnum.USER_UPDATE)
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
@login_required
@maintenance_required
@check(PermissionEnum.USER_UPDATE)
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
            flash('El email ya está en uso por otro usuario.', 'error')
            return render_template(EDIT_TEMPLATE, user=user)
        # Validar longitud mínima de contraseña si se cambia
        if password and password.strip() and len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
            return render_template(EDIT_TEMPLATE, user=user)
        
        # Preparar datos para actualizar
        update_data = {
            'email': email,
            'name': nombre,
            'lastname': apellido,
            'active': active,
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
@login_required
@maintenance_required
@check(PermissionEnum.USER_DESTROY)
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
@login_required
@maintenance_required
@check(PermissionEnum.USER_SHOW)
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



# Perfil del usuario autenticado
@bp.route('/perfil')
@login_required
@maintenance_required
def perfil():
    from src.web.handlers.auth import has_permission
    user_id = session.get('user_id')
    user = User.find_by_id(user_id)
    if not user:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('home'))
    can_edit = has_permission(PermissionEnum.USER_UPDATE.value)
    return render_template('user/perfil.html', user=user, can_edit=can_edit)

# Editar perfil propio
@bp.route('/perfil/editar', methods=['GET', 'POST'])
@login_required
@maintenance_required
def perfil_editar():
    from src.web.handlers.auth import has_permission
    user_id = session.get('user_id')
    user = User.find_by_id(user_id)
    if not user:
        flash('Usuario no encontrado', 'error')
        return redirect(url_for('user.perfil'))
    if not has_permission(PermissionEnum.USER_UPDATE.value):
        flash('No tienes permiso para editar tu perfil.', 'error')
        return redirect(url_for('user.perfil'))
    if request.method == 'POST':
        nombre = request.form.get('nombre')
        apellido = request.form.get('apellido')
        email = request.form.get('email')
        password = request.form.get('password')
        avatar = request.form.get('avatar')  
        # Validar email único (solo si cambió)
        if email != user.email and User.exists_by_email(email):
            flash('El email ya está en uso por otro usuario.', 'error')
            return render_template('user/perfil_editar.html', user=user)
        # Validar longitud mínima de contraseña si se cambia
        if password and password.strip() and len(password) < 8:
            flash('La contraseña debe tener al menos 8 caracteres.', 'error')
            return render_template('user/perfil_editar.html', user=user)
        update_data = {
            'name': nombre,
            'lastname': apellido,
            'email': email,
            'avatar': avatar
        }

        if 'avatar' in request.files and request.files['avatar'].filename != '':
            file = request.files['avatar']
            size = fstat(file.fileno()).st_size
            bucket_name = current_app.config['MINIO_BUCKET']
            object_name = f'avatars/user_{user.id}-{file.filename}'

            client = current_app.storage
            client.put_object(
                bucket_name= bucket_name,
                object_name= object_name,
                data= file,
                length= size,
                content_type= file.content_type,
            )

            update_data['avatar'] = object_name

        if password and password.strip():
            update_data['password'] = password
        user.update(**update_data)
        flash('Perfil actualizado exitosamente', 'success')
        return redirect(url_for('user.perfil'))
    return render_template('user/perfil_editar.html', user=user)

# Funciones auxiliares

def _get_form_data(include_role=False, include_confirm_password=False):
    data = {
        'email': request.form.get('email'),
        'nombre': request.form.get('nombre'),
        'apellido': request.form.get('apellido'),
        'password': request.form.get('password')
    }
    
    if include_role:
        data['role'] = request.form.get('role')
    
    if include_confirm_password:
        data['confirm_password'] = request.form.get('confirm_password')
    
    return data

def _validate_basic_fields(data, required_fields):
    if not all(data.get(field) for field in required_fields):
        return REQUIRED_FIELDS_MSG
    return None

def _create_user_registration(email, nombre, apellido, password):
    user_data = UserRegistration()
    user_data.email = email
    user_data.name = nombre
    user_data.lastaname = apellido
    user_data.password = password
    return user_data

def _get_roles_for_template():
    return [(role.value, role.name.replace('_', ' ').title()) for role in RoleEnum]

def _handle_user_creation_error(template, error, **template_kwargs):
    if isinstance(error, ValueError):
        error_msg = str(error)
    else:
        error_msg = f"Error al procesar la solicitud: {str(error)}"
    
    return render_template(template, error=error_msg, **template_kwargs)

