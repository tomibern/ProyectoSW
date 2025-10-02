"""
Controller de autenticación
Maneja el login y logout de usuarios siguiendo el patrón MVC
"""

from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash
from ...core.board.user import User

# Crear el blueprint para autenticación
bp = Blueprint("auth", __name__, url_prefix="/auth")

# Constante para evitar duplicación de literales
LOGIN_ROUTE = "auth.login"


@bp.route("/login", methods=["GET", "POST"])
def login():
    """
    Renderiza el formulario de login y procesa la autenticación
    """
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")
        remember_me = request.form.get("remember_me")
        
        # Validación básica
        if not email or not password:
            flash("Por favor, complete todos los campos.", "error")
            return render_template("login.html")
        
        # Buscar usuario por email
        user = User.find_by_email(email)
        
        if user and user.check_password(password):
            # Login exitoso
            session["user_id"] = user.id
            session["user_email"] = user.email
            session["user_role"] = user.role.name.value if user.role else "user"
            
            # Configurar duración de sesión si "recordarme" está marcado
            if remember_me:
                session.permanent = True
            
            flash(f"¡Bienvenido/a, {user.name}!", "success")
            
            # Redirigir a la página solicitada o al home
            next_page = request.args.get("next")
            return redirect(next_page or url_for("home"))
        else:
            # Credenciales incorrectas
            flash("Email o contraseña incorrectos.", "error")
    
    return render_template("login.html")


@bp.route("/logout")
def logout():
    """
    Cierra la sesión del usuario
    """
    user_name = session.get("user_email", "Usuario")
    
    # Limpiar la sesión
    session.clear()
    
    flash(f"Has cerrado sesión correctamente, {user_name}.", "success")
    return redirect(url_for(LOGIN_ROUTE))


# Funciones auxiliares para el manejo de sesiones
def is_authenticated():
    """
    Verifica si el usuario está autenticado
    """
    return "user_id" in session


def get_current_user():
    """
    Obtiene el usuario actual de la sesión
    """
    if is_authenticated():
        user_id = session.get("user_id")
        return User.find_by_id(user_id)
    return None


def require_auth(f):
    """
    Decorador para rutas que requieren autenticación
    """
    from functools import wraps
    
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated():
            flash("Debes iniciar sesión para acceder a esta página.", "warning")
            return redirect(url_for(LOGIN_ROUTE, next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def require_role(role_name):
    """
    Decorador para rutas que requieren un rol específico
    """
    def decorator(f):
        from functools import wraps
        
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not is_authenticated():
                flash("Debes iniciar sesión para acceder a esta página.", "warning")
                return redirect(url_for(LOGIN_ROUTE, next=request.url))
            
            user_role = session.get("user_role")
            if user_role != role_name:
                flash("No tienes permisos para acceder a esta página.", "error")
                return redirect(url_for("home"))
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator
