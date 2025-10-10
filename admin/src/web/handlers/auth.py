from functools import wraps
from flask import session, redirect, url_for, flash, abort
from src.core.board.user import User

def is_authenticated(session) -> bool:
    return session.get("user_id") is not None

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not is_authenticated(session):
            flash("Por favor, inicie sesión para acceder a esta página.", "warning")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def has_permission(permission):
    user_id = session.get("user_id")
    if not user_id:
        return False
    user = User.find_by_id(user_id)
    if not user or not user.role:
        return False
    return user.role.has_permission(permission)

def check(permission):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            if not has_permission(permission):
                return abort(403)
            return f(*args, **kwargs)
        return decorated_function
    return decorator
