# admin/web/api/sitios/resenas.py
from flask import Blueprint, jsonify, request
from src.core.board.resena import Resena
from src.core.board.user import User
from src.web.handlers.jwt_helpers import get_current_user_id, jwt_required

resenas_api = Blueprint('resenas_api_bp', __name__)


@resenas_api.route("/sites/<int:sitio_id>/reviews", methods=["GET"])
def listar_resenias(sitio_id):
    # Obtener user_id si está autenticado (opcional)
    current_user_id = get_current_user_id()
    
    resenas, total, total_paginas = Resena.buscar_con_filtros({"sitio_id": sitio_id, "estado": "APROBADA"})
    return jsonify([{
        "id": r.id,
        "usuario_id": r.usuario_id,
        "usuario_nombre": r.usuario.usuario.name,
        "usuario_apellido": r.usuario.usuario.lastname,
        "calificacion": r.calificacion,
        "contenido": r.contenido,
        "estado": r.estado,
        "fecha_creacion": r.fecha_creacion.isoformat(),
        "es_autor": r.usuario_id == current_user_id if current_user_id else False
    } for r in resenas])

@resenas_api.route("/sites/<int:sitio_id>/reviews", methods=["POST"])
@jwt_required
def crear_resenia(current_user_id, sitio_id):
    data = request.json
    datos = {
        "sitio_id": sitio_id,
        "usuario_id": current_user_id,
        "calificacion": data["calificacion"],
        "contenido": data["contenido"]
    }
    resena = Resena.crear(datos)
    return jsonify({"message": "Reseña creada", "id": resena.id}), 201

@resenas_api.route("/reviews/<int:resena_id>", methods=["DELETE"])
@jwt_required
def eliminar_resenia(current_user_id, resena_id):
    """Elimina una reseña solo si pertenece al usuario autenticado"""
    if Resena.delete_by_id(resena_id, current_user_id):
        return jsonify({"message": "Reseña eliminada exitosamente"}), 200
    return jsonify({"error": "Reseña no encontrada o no tienes permiso para eliminarla"}), 404
