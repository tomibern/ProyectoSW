from functools import wraps
from flask import session, render_template
from src.core.database import db
from src.core.board.flags.flags import Flag, FlagEnum

def block_if_flag_active(for_admin=True):
    """
    Decorador que bloquea rutas según las flags activas.
    - Los system admins siempre pueden acceder.
    - for_admin=True revisa solo flags de administración.
    - for_admin=False revisa flags del portal y otras funcionalidades.
    """
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # Permitir acceso a system admins
            if session.get("system_admin"):
                return f(*args, **kwargs)

            # Selección de flags según tipo de ruta
            flags_to_check = [FlagEnum.ADMIN_MAINTENANCE_MODE.value] if for_admin else [
                FlagEnum.PORTAL_PUBLIC_MODE.value, FlagEnum.REVIEWS_ENABLED.value
            ]

            # Revisar si alguna flag está activa
            for flag_name in flags_to_check:
                flag = db.session.query(Flag).filter_by(name=flag_name).first()
                if flag and flag.value:
                    # Mostrar mensaje de la DB si existe
                    return render_template("maintenance.html", message=flag.message or "Sistema en mantenimiento.")

            # Si ninguna flag bloquea, continuar con la ruta
            return f(*args, **kwargs)
        return decorated_function
    return decorator