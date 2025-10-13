from dataclasses import dataclass
from flask import render_template

# Objeto para crear un error y definirle los valores según su tipo.
@dataclass
class HTTPError:
    code: int
    message: str
    description: str

# Error 404 - Página no encontrada
def not_found(e):
    error = HTTPError(
        code=404,
        message="Página no encontrada",
        description="La página solicitada no existe"
    )
    return render_template('error.html', error=error), 404

# Error 401 - No autorizado
def unauthorized(e):
    error = HTTPError(
        code=401,
        message="Acceso no autorizado",
        description="No tenés permisos para acceder a esta página."
    )
    return render_template("error.html", error=error), 401

# Error 403 - Prohibido
def forbidden(e):
    error = HTTPError(
        code=403,
        message="Acceso prohibido",
        description="No tenés permisos suficientes para acceder a esta página o funcionalidad."
    )
    return render_template("error.html", error=error), 403

# Error 500 - Error interno del servidor
def internal_error(e):
    error = HTTPError(
        code=500,
        message="Error interno",
        description="Ocurrió un problema inesperado en el servidor."
    )
    return render_template("error.html", error=error), 500