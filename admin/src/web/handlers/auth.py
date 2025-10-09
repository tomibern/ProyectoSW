from functools import wraps
from flask import session, redirect, url_for, flash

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
