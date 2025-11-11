# admin/web/api/sitios.py
from flask import Blueprint, jsonify, request
from src.core.board.sitiosHistoricos import SitiosHistoricos as Sitio
from src.core.board.user import User
from src.core.database import db 
from src.core.board.resena import Resena

sitios_api = Blueprint('sitios_api', __name__)

# Obtener todos los sitios
@sitios_api.route('/sites', methods=['GET'])
def obtener_sitios():
    sitios = db.session.query(Sitio).all()
    return jsonify([s.to_dict() for s in sitios])


@sitios_api.route("/sites", methods=["POST"])
def crear_sitio():
    usuario = get_current_user() #Deberia ser el metodo que obtiene el usuario logueado
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    data = request.json
    sitio = Sitio(
        name=data["name"],
        descripcionBreve=data["short_description"],
        descripcionCompleta=data["description"],
        ciudad=data["city"],
        provincia=data["province"],
        ubicacionGeo=f'POINT({data["long"]} {data["lat"]})',
        estadoConservacion=data["state_of_conservation"],
        categoria=data.get("category", "general"),
        isVisible=True
    )
    db.session.add(sitio)
    db.session.commit()
    return jsonify(sitio.to_dict()), 201

    # Obtener detalle de un sitio por ID
@sitios_api.route("/sites/<int:sitio_id>", methods=["GET"])
def obtener_sitio_por_id(sitio_id):
    sitio = db.session.get(Sitio, sitio_id)
    if not sitio:
        return jsonify({"error": "Sitio no encontrado"}), 404
    return jsonify(sitio.to_dict())


@sitios_api.route("/sites/favorites", methods=["GET"])
def listar_favoritos():
    usuario = get_current_user() 
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    favoritos = [s.to_dict() for s in usuario.favoritos]
    return jsonify(favoritos)


@sitios_api.route("/sites/<int:sitio_id>/favorite", methods=["POST"])
def agregar_favorito(sitio_id):
    usuario = get_current_user() #Deberia ser el metodo que obtiene el usuario logueado
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    sitio = db.session.get(Sitio, sitio_id)
    if sitio not in usuario.favoritos:
        usuario.favoritos.append(sitio)
        db.session.commit()
    return jsonify({"message": "Agregado a favoritos"}), 201


@sitios_api.route("/sites/<int:sitio_id>/favorite", methods=["DELETE"])
def quitar_favorito(sitio_id):
    usuario = get_current_user() 
    if not usuario:
        return jsonify({"error": "No autenticado"}), 401

    sitio = db.session.get(Sitio, sitio_id)
    if sitio in usuario.favoritos:
        usuario.favoritos.remove(sitio)
        db.session.commit()
    return jsonify({"message": "Eliminado de favoritos"}), 200


# Listar reseñas de un sitio
@sitios_api.route("/sites/<int:sitio_id>/reviews", methods=["GET"])
def listar_reseñas(sitio_id):
    resenas, total, total_paginas = Resena.buscar_con_filtros({"sitio_id": sitio_id})
    return jsonify([{
        "id": r.id,
        "usuario_alias": r.usuario_alias,
        "calificacion": r.calificacion,
        "contenido": r.contenido,
        "estado": r.estado,
        "fecha_creacion": r.fecha_creacion.isoformat()
    } for r in resenas])

# Crear reseña
@sitios_api.route("/sites/<int:sitio_id>/reviews", methods=["POST"])
def crear_reseña(sitio_id):
    data = request.json
    datos = {
        "sitio_id": sitio_id,
        "usuario_email": data["email"],
        "usuario_alias": data["alias"],
        "calificacion": data["calificacion"],
        "contenido": data["contenido"]
    }
    resena = Resena.crear(datos)
    return jsonify({"message": "Reseña creada", "id": resena.id}), 201
