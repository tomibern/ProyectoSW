from flask import Blueprint, jsonify, request
from src.core.board.user import User
from flask import session
from src.core.board.resena import Resena
from src.core.board.sitiosHistoricos import SitiosHistoricos as Sitio

profile_api = Blueprint('profile_api', __name__)


def get_current_user():
    """Obtener el usuario autenticado a partir de la sesión de Flask.

    Usa la misma clave de sesión ('user_id') que el resto de la app (ver handlers/auth.py).
    Devuelve None si no hay usuario en sesión.
    """
    user_id = session.get("user_id")
    if not user_id:
        return None
    return User.find_by_id(user_id)


@profile_api.route('/profile', methods=['GET'])
def perfil():
    """Cabecera de perfil: muestra información básica del usuario (nombre, email, avatar).

    Devuelve 401 si no hay usuario autenticado (temporalmente se usa el primer usuario de la BD).
    """
    usuario = get_current_user()
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    data = {
        "id": usuario.id,
        "name": usuario.name,
        "lastname": getattr(usuario, 'lastname', None),
        "email": usuario.email,
        "avatar": getattr(usuario, 'avatar', None),
    }
    return jsonify(data)


@profile_api.route('/profile/reviews', methods=['GET'])
def mis_reseñas():
    """Listado paginado de reseñas del usuario.

    Query params: pagina, por_pagina (default 25), orden (fecha_creacion), direccion (asc/desc)
    """
    usuario = get_current_user()
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    pagina = int(request.args.get('pagina', 1))
    por_pagina = int(request.args.get('por_pagina', 25))
    orden = request.args.get('orden', 'fecha_creacion')
    direccion = request.args.get('direccion', 'desc')

    filtros = {"usuario_email": usuario.email}
    resenas, total, total_paginas = Resena.buscar_con_filtros(filtros, orden=orden, direccion=direccion, pagina=pagina, por_pagina=por_pagina)

    if not resenas:
        return jsonify({"message": "Aún no escribiste reseñas.", "data": [], "total": 0, "total_paginas": 0}), 200

    items = [{
        "id": r.id,
        "sitio_id": r.sitio_id,
        "calificacion": r.calificacion,
        "fecha": r.fecha_creacion.isoformat(),
        "extracto": (r.contenido[:200] + '...') if len(r.contenido) > 200 else r.contenido
    } for r in resenas]

    return jsonify({"data": items, "total": total, "total_paginas": total_paginas})


@profile_api.route('/profile/favorites', methods=['GET'])
def mis_favoritos():
    """Listado paginado de sitios favoritos del usuario.

    Query params: pagina, por_pagina (default 25), orden (fecha_creacion/campo sitio), direccion (asc/desc)
    """
    usuario = get_current_user()
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    pagina = int(request.args.get('pagina', 1))
    por_pagina = int(request.args.get('por_pagina', 25))
    orden = request.args.get('orden', 'fecha_creacion')
    direccion = request.args.get('direccion', 'desc')

    sitios, total, total_paginas = Sitio.favorites_for_user(usuario.id, pagina=pagina, por_pagina=por_pagina, orden=orden, direccion=direccion)

    if not sitios:
        return jsonify({"message": "Aún no marcaste ningún sitio como favorito.", "data": [], "total": 0, "total_paginas": 0}), 200

    items = [s.to_dict() for s in sitios]
    return jsonify({"data": items, "total": total, "total_paginas": total_paginas})
