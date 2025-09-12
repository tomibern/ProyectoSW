from dataclasses import dataclass
from flask import render_template

@dataclass
class HTTPError:
    code: int
    message: str
    description: str


def not_found(o):
    error = HTTPError(
        code=404,
        message="Página no encontrada",
        description="La página solicitada no existe"
    )
    return render_template('error.html'), 404