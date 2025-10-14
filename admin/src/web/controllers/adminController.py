from flask import Blueprint, render_template, abort, flash, redirect, url_for, request
from src.core.database import db
from src.core.board.flags.flags import Flag, FlagEnum
from src.core.board.flags.decorator import block_if_flag_active
from datetime import datetime
from flask import session
from src.core.board.permissions import PermissionEnum
from src.web.handlers.auth import login_required, check

# Blueprint para las vistas de administración
bp = Blueprint('admin', __name__, url_prefix='/admin')

@bp.route('/dashboard')
@login_required
@check(PermissionEnum.FEATURE_FLAG_READ)
def dashboard():
    # Se obtienen todas las feature flags para mostrarlas en el panel de administración
    feature_flags = db.session.query(Flag).all()
    return render_template('admin/funcionalidades.html', feature_flags=feature_flags)

@bp.route("/toggle_flag/<flag_name>", methods=["POST"])
@login_required
@check(PermissionEnum.FEATURE_FLAG_UPDATE)
def toggle_flag(flag_name):
    # Se busca la flag por su nombre
    flag = db.session.query(Flag).filter_by(name=flag_name).first()
    if not flag:
        abort(404, description="Flag no encontrada")

    # Cambia el estado de la flag (ON/OFF)
    flag.value = not flag.value

    # Registra quién y cuándo hizo el cambio
    flag.last_modified = datetime.utcnow()
    flag.modified_by_id = session.get("user_id")

    db.session.commit()

    # Muestra un mensaje de confirmación al usuario
    flash(f"Flag '{flag_name}' actualizada a {'ON' if flag.value else 'OFF'}", "success")
    return redirect(url_for("admin.dashboard"))

@bp.route("/update_message/<flag_name>", methods=["POST"])
@login_required
@check(PermissionEnum.FEATURE_FLAG_UPDATE)
def update_message(flag_name):
    # Se busca la flag por su nombre
    flag = db.session.query(Flag).filter_by(name=flag_name).first()
    if not flag:
        abort(404, description="Flag no encontrada")

    nuevo_mensaje = request.form.get("mensaje", "").strip()

    if not nuevo_mensaje:
        flash("El mensaje no puede estar vacío.", "danger")
        return redirect(url_for("admin.dashboard"))

    # Actualiza el mensaje y metadatos
    flag.message = nuevo_mensaje
    flag.last_modified = datetime.utcnow()
    flag.modified_by_id = session.get("user_id")

    db.session.commit()
    flash(f"Mensaje de la flag '{flag_name}' actualizado correctamente.", "success")
    return redirect(url_for("admin.dashboard"))
