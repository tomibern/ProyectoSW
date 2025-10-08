from flask import session, render_template
from functools import wraps
from src.core.database import db
from src.core.board.flags.flags import Flag, FlagEnum

def maintenance_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # Consultar la flag de mantenimiento
        flag = db.session.query(Flag).filter_by(name=FlagEnum.ADMIN_MAINTENANCE_MODE.value).first()

        # Si la flag está activa y el usuario NO es system admin → mostrar mantenimiento
        if flag and flag.value and not session.get("system_admin"):
            message = flag.message if flag.message else "El sistema está en mantenimiento."
            return render_template("maintenance.html", maintenance=True, message=message)

        # Si la flag está apagada o el usuario es admin → continuar normal
        return f(*args, **kwargs)

    return decorated_function