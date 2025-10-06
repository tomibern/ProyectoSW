from flask import Blueprint, render_template, request, redirect, url_for, flash
from src.core.auth import check_user, get_user_by_email, create_session,clear_session

bp = Blueprint("auth", __name__, url_prefix="/auth")

# Constante para evitar duplicación de literales
LOGIN_ROUTE = "auth.login"


@bp.route("/", methods=["GET"])
def login():
    return render_template("login.html")

@bp.route("/authenticate", methods=["POST"])
def authenticate():
        email = request.form.get("email")
        password = request.form.get("password")
        
        if not email or not password:
            flash("Por favor, complete todos los campos.", "error")
            return render_template("login.html")
        
        user = get_user_by_email(email)
        
        if (user is None) or (not check_user(user, password)):
            flash("Email o contraseña incorrectos.", "error")
            return render_template("login.html")
        if(not user.is_active):
            flash("La cuenta esta desactivada.", "error")
            return render_template("login.html")
        else:
            create_session(user)
            flash(f"¡Bienvenido/a, {user.name}!", "success")
            
            # Redirigir a la página solicitada o al home
            next_page = request.args.get("next")
            return redirect(next_page or url_for("home"))
    
@bp.route("/logout")
def logout():
    if(clear_session()):
        flash("Has cerrado sesión correctamente.", "success")
        return redirect(url_for(LOGIN_ROUTE))
    else:
        flash("No había ninguna sesión activa.", "info")

