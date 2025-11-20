from flask import Blueprint, jsonify, request, session
from src.core.board.user import User
from src.core.board.resena import Resena
from src.core.board.sitiosHistoricos import SitiosHistoricos as Sitio
from src.web.handlers.jwt_helpers import jwt_required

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


@profile_api.route('/profile/reviews', methods=['GET'])
@jwt_required
def mis_resenas(current_user_id: int):
    """Listado paginado de reseñas del usuario.

    Query params (acepta aliases):
      - pagina / page (default 1)
      - por_pagina / limit (default 25)
      - orden / sort (campo) (default 'fecha_creacion')
      - direccion / order (asc/desc) (default 'desc')
    """
    # obtener usuario a partir del user_id provisto por el decorador jwt_required
    usuario = User.find_by_id(current_user_id)
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    pagina = int(request.args.get('pagina') or request.args.get('page') or 1)
    por_pagina = int(request.args.get('por_pagina') or request.args.get('limit') or 25)
    orden = request.args.get('orden') or request.args.get('sort') or 'fecha_creacion'
    direccion = request.args.get('direccion') or request.args.get('order') or 'desc'

    # Filtrar por usuario_id directamente
    filtros = {"usuario_id": current_user_id}
    resenas, total, total_paginas = Resena.buscar_con_filtros(
        filtros,
        orden=orden,
        direccion=direccion,
        pagina=pagina,
        por_pagina=por_pagina,
    )

    if not resenas:
        return jsonify({"message": "Aún no escribiste reseñas.", "data": [], "total": 0, "total_paginas": 0}), 200

    items = [{
        "id": r.id,
        "sitio_id": r.sitio_id,
        "calificacion": r.calificacion,
        "fecha": r.fecha_creacion.isoformat(),
        "extracto": (r.contenido[:200] + '...') if len(r.contenido) > 200 else r.contenido,
        "nombre_sitio": r.sitio_name,
        "estado": r.estado,  # Se envía tal como está en la DB: "PENDIENTE", "APROBADA", "RECHAZADA"
        "motivo_rechazo": r.motivo_rechazo
    } for r in resenas]

    return jsonify({"data": items, "total": total, "total_paginas": total_paginas})


@profile_api.route('/profile/favorites', methods=['GET'])
@jwt_required
def mis_favoritos(current_user_id: int):
    """Listado paginado de sitios favoritos del usuario.
    Query params (acepta aliases): pagina/page, por_pagina/limit, orden, direccion/order
    """
    usuario = User.find_by_id(current_user_id)
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    pagina = int(request.args.get('pagina') or request.args.get('page') or 1)
    por_pagina = int(request.args.get('por_pagina') or request.args.get('limit') or 25)
    orden = request.args.get('orden') or request.args.get('order') or 'fecha_creacion'
    direccion = request.args.get('direccion') or request.args.get('order') or 'desc'

    sitios, total, total_paginas = Sitio.favorites_for_user(usuario.id, pagina=pagina, por_pagina=por_pagina, orden=orden, direccion=direccion)

    if not sitios:
        return jsonify({"message": "Aún no marcaste ningún sitio como favorito.", "data": [], "total": 0, "total_paginas": 0}), 200

    items = [s.to_dict() for s in sitios]
    return jsonify({"data": items, "total": total, "total_paginas": total_paginas})
