# admin/web/api/sitios.py
from flask import Blueprint, jsonify, request
from src.core.board.sitiosHistoricos import SitiosHistoricos as Sitio
from src.core.board.user import User
from src.core.database import db
from src.core.board.resena import Resena
from src.web.handlers.jwt_helpers import get_current_user_id,jwt_required
from src.core.board.user import User
sitios_api = Blueprint('sitios_api_bp', __name__, url_prefix='/api/sitios')


# Obtener todos los sitios
@sitios_api.route('', methods=['GET'])
def obtener_sitios():
    sitios = Sitio.get_all()
    return jsonify([s.to_dict() for s in sitios])

@sitios_api.route('/recent', methods=['GET'])
def obtener_sitios_recientes():
    sitios = Sitio.masRecientes()
    return jsonify([s.to_dict() for s in sitios])


@sitios_api.route("", methods=["POST"])
@jwt_required
def crear_sitio():

    data = request.json or {}
    sitio = Sitio.create_from_dict(data)
    return jsonify(sitio.to_dict()), 201

    # Obtener detalle de un sitio por ID
@sitios_api.route("/<int:sitio_id>", methods=["GET"])
def obtener_sitio_por_id(sitio_id):
    sitio = Sitio.get_by_id(sitio_id)
    if not sitio:
        return jsonify({"error": "Sitio no encontrado"}), 404
    return jsonify(sitio.to_dict())


# Listar favoritos
@sitios_api.route("/favorites", methods=["GET"])
@jwt_required
def listar_favoritos():
    usuario = User.find_by_id(get_current_user_id())
    favoritos = [f.sitio.to_dict() for f in usuario.favoritos_usuario]
    return jsonify(favoritos)


@sitios_api.route("/<int:sitio_id>/favorite", methods=["POST"])
@jwt_required
def agregar_favorito(sitio_id):
    usuario = User.find_by_id(get_current_user_id())

    sitio = Sitio.get_by_id(sitio_id)
    if not sitio:
        return jsonify({"error": "Sitio no encontrado"}), 404
    fav = Sitio.add_favorite(sitio_id, usuario.id)
    if fav is None:
        return jsonify({"error": "Sitio no encontrado"}), 404
    return jsonify({"message": "Agregado a favoritos"}), 201

@sitios_api.route("/<int:sitio_id>/favorite", methods=["DELETE"])
@jwt_required
def quitar_favorito(sitio_id):
    usuario = User.find_by_id(get_current_user_id())

    removed = Sitio.remove_favorite(sitio_id, usuario.id)
    if removed:
        return jsonify({"message": "Eliminado de favoritos"}), 200
    return jsonify({"message": "No existía favorito"}), 200


# Listar reseñas de un sitio
@sitios_api.route("/<int:sitio_id>/reviews", methods=["GET"])
def listar_resenias(sitio_id):
    resenas, total, total_paginas = Resena.buscar_con_filtros({"sitio_id": sitio_id})
    return jsonify([{
        "id": r.id,
        "usuario_nombre": r.usuario.name,
        "usuario_apellido": r.usuario.lastname,
        "calificacion": r.calificacion,
        "contenido": r.contenido,
        "estado": r.estado,
        "fecha_creacion": r.fecha_creacion.isoformat()
    } for r in resenas])

# Crear reseña
@sitios_api.route("/<int:sitio_id>/reviews", methods=["POST"])
@jwt_required
def crear_resenia(sitio_id):
    usuario = User.find_by_id(get_current_user_id())
    data = request.json
    datos = {
        "sitio_id": sitio_id,
        "usuario_id": usuario.id,
        "calificacion": data["calificacion"],
        "contenido": data["contenido"]
    }
    resena = Resena.crear(datos)
    return jsonify({"message": "Reseña creada", "id": resena.id}), 201


# Comprobar si un sitio es favorito del usuario actual
@sitios_api.route("/<int:sitio_id>/is_favorite", methods=["GET"])
@jwt_required
def is_favorite(sitio_id):
    """Devuelve si el sitio es favorito del usuario autenticado.

    Respuesta: { "is_favorite": true|false }
    """
    usuario = User.find_by_id(get_current_user_id())
    if not usuario:
        return jsonify({"error": "Usuario no autenticado"}), 401

    # Método de instancia
    is_fav = usuario.is_favourite(sitio_id)

    return jsonify({"is_favorite": is_fav})

