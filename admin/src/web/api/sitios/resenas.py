# admin/web/api/sitios/resenas.py
from flask import Blueprint, jsonify, request
from src.core.board.resena import Resena
from src.core.board.user import User
from src.web.handlers.jwt_helpers import get_current_user_id, jwt_required

resenas_api = Blueprint('resenas_api_bp', __name__)


@resenas_api.route("/sites/<int:sitio_id>/reviews", methods=["GET"])
def listar_resenias(sitio_id):
    resenas, total, total_paginas = Resena.buscar_con_filtros({"sitio_id": sitio_id, "estado": "APROBADA"})
    return jsonify([{
        "id": r.id,
        "usuario_nombre": r.usuario.usuario.name,
        "usuario_apellido": r.usuario.usuario.lastname,
        "calificacion": r.calificacion,
        "contenido": r.contenido,
        "estado": r.estado,
        "fecha_creacion": r.fecha_creacion.isoformat()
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
