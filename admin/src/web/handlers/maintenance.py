from flask import session, render_template, redirect, url_for
from functools import wraps
from src.core.database import db
from src.core.board.flags.flags import Flag, FlagEnum

def maintenance_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Solo los system_admin pueden ver la app completa
        if not session.get("system_admin"):
            flag = db.session.query(Flag).filter_by(name=FlagEnum.ADMIN_MAINTENANCE_MODE.value).first()
            message = flag.message if flag and flag.message else "El sistema está en mantenimiento."
            return render_template("maintenance.html", maintenance=True, message=message)
        return f(*args, **kwargs)
    return decorated_function