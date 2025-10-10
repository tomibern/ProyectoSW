from flask import Blueprint, render_template
from flask import abort, flash, redirect, url_for
from src.core.database import db
from src.core.board.flags.flags import Flag, FlagEnum   
from src.core.board.flags.decorator import block_if_flag_active    
from datetime import datetime
from flask import session
from src.core.board.permissions import PermissionEnum
from src.web.handlers.auth import login_required, check


bp = Blueprint('admin', __name__, url_prefix='/admin')



@bp.route('/dashboard')
@login_required
@check(PermissionEnum.FEATURE_FLAG_READ)
def dashboard():
    feature_flags = db.session.query(Flag).all()
    return render_template('admin/funcionalidades.html', feature_flags=feature_flags)



@bp.route("/toggle_flag/<flag_name>", methods=["POST"])
@login_required
@check(PermissionEnum.FEATURE_FLAG_UPDATE)
def toggle_flag(flag_name):
    flag = db.session.query(Flag).filter_by(name=flag_name).first()
    if not flag:
        abort(404, description="Flag no encontrada")

    # Cambiar valor
    flag.value = not flag.value

    # Auditoría
    flag.last_modified = datetime.utcnow()
    flag.modified_by_id = session.get("user_id") 

    db.session.commit()

    flash(f"Flag '{flag_name}' actualizada a {'ON' if flag.value else 'OFF'}", "success")
    return redirect(url_for("admin.dashboard"))
