# admin/web/api/sitios.py
from flask import Blueprint, jsonify, request
from src.core.board.sitiosHistoricos import SitiosHistoricos as Sitio
from src.core.board.user import User
from src.core.database import db
from src.web.handlers.jwt_helpers import get_current_user_id, jwt_required

sitios_api = Blueprint('sitios_api_bp', __name__)


# Obtener todos los sitios
@sitios_api.route('', methods=['GET'])
def obtener_sitios():
    sitios = Sitio.get_all()
    return jsonify([s.to_dict() for s in sitios])

@sitios_api.route('/recent', methods=['GET'])
def obtener_sitios_recientes():
    sitios = Sitio.masRecientes()
    return jsonify([s.to_dict() for s in sitios])

@sitios_api.route("/top", methods=["GET"])
def mejor_puntuados():
    limit = request.args.get('limit', 10, type=int)
    resultados = Sitio.top_puntuados(limit=limit)
    
    # Transformar tuplas a diccionarios
    sitios_top = []
    for sitio, promedio, total_resenas in resultados:
        sitio_dict = sitio.to_dict()
        sitio_dict['promedio_calificacion'] = float(promedio)
        sitio_dict['cantidad_resenas'] = total_resenas
        sitios_top.append(sitio_dict)
    
    return jsonify(sitios_top), 200

@sitios_api.route("", methods=["POST"])
def crear_sitio(current_user_id):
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


@sitios_api.route("/favorites", methods=["GET"])
@jwt_required
def listar_favoritos(current_user_id):
    usuario = User.find_by_id(current_user_id)
    sitios, total, total_paginas = Sitio.favorites_for_user(usuario.id)
    if not sitios:
        return jsonify({"message": "Aún no marcaste ningún sitio como favorito."})
    favoritos = [s.to_dict() for s in sitios]
    return jsonify(favoritos)


@sitios_api.route("/<int:sitio_id>/favorite", methods=["POST"])
@jwt_required
def agregar_favorito(current_user_id, sitio_id):
    usuario = User.find_by_id(current_user_id)

    sitio = Sitio.get_by_id(sitio_id)
    if not sitio:
        return jsonify({"error": "Sitio no encontrado"}), 404
    fav = Sitio.add_favorite(sitio_id, usuario.id)
    if fav is None:
        return jsonify({"error": "Sitio no encontrado"}), 404
    return jsonify({"message": "Agregado a favoritos"}), 201

@sitios_api.route("/<int:sitio_id>/favorite", methods=["DELETE"])
@jwt_required
def quitar_favorito(current_user_id, sitio_id):
    usuario = User.find_by_id(current_user_id)

    removed = Sitio.remove_favorite(sitio_id, usuario.id)
    if removed:
        return jsonify({"message": "Eliminado de favoritos"}), 200
    return jsonify({"message": "No existía favorito"}), 200

@sitios_api.route("/<int:sitio_id>/is_favorite", methods=["GET"])
@jwt_required
def es_favorito(current_user_id, sitio_id):
    usuario = User.find_by_id(current_user_id)
    if not usuario:
        return jsonify({"error": "Usuario no encontrado"}), 404
    
    is_fav = usuario.is_favorite(sitio_id)
    return jsonify({"is_favorite": is_fav}), 200

@sitios_api.route("/<int:sitio_id>/images", methods=["GET"])
def obtener_imagenes_sitio(sitio_id):
    sitio = Sitio.get_by_id(sitio_id)
    if not sitio:
        return jsonify({"error": "Sitio no encontrado"}), 404
    
    imagenes = sitio.imagenes if sitio.imagenes else []
    return jsonify([{"id": img.id, "url_imagen": img.url_imagen} for img in imagenes]), 200


# endpoint para búsqueda y filtros
@sitios_api.route('/search', methods=['GET'])
def buscar_sitios():
    """Búsqueda y filtrado de sitios con paginación"""
    # Obtener parámetros de búsqueda y filtros
    q = request.args.get('q', type=str)
    ciudad = request.args.get('ciudad', type=str)
    provincia = request.args.get('provincia', type=str)
    tags = request.args.getlist('tags[]')  # Para múltiples tags
    estado = request.args.get('estado', type=str)
    ordenar_por = request.args.get('ordenar_por', 'fechaDeRegistro', type=str)
    direccion = request.args.get('direccion', 'desc', type=str)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 25, type=int)
    solo_favoritos = request.args.get('solo_favoritos', 'false', type=str).lower() == 'true'
    
    # Obtener user_id si está autenticado
    user_id = get_current_user_id()
    
    # Buscar y filtrar
    sitios, total, total_paginas = Sitio.search_and_filter(
        q=q,
        ciudad=ciudad,
        provincia=provincia,
        tags=[int(t) for t in tags if t.isdigit()] if tags else None,
        estado=estado,
        ordenar_por=ordenar_por,
        direccion=direccion,
        page=page,
        per_page=per_page,
        user_id=user_id,
        solo_favoritos=solo_favoritos
    )
    
    return jsonify({
        'sitios': [s.to_dict() for s in sitios],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_paginas': total_paginas
    })

# para obtener opciones de filtros
@sitios_api.route('/filtros', methods=['GET'])
def obtener_opciones_filtros():
    """Devuelve las opciones disponibles para los filtros"""
    from src.core.board.tag import Tag
    
    ciudades = Sitio.get_unique_ciudades()
    provincias = Sitio.get_unique_provincias()
    estados = Sitio.get_unique_estados()
    tags = Tag.get_all()
    
    return jsonify({
        'ciudades': ciudades,
        'provincias': provincias,
        'estados': estados,
        'tags': [{'id': t.id, 'nombre': t.nombre} for t in tags]
    })

# para búsqueda por cercanía geográfica
@sitios_api.route('/nearby', methods=['GET'])
def buscar_sitios_cercanos():
    """Búsqueda de sitios cercanos a un punto geográfico"""
    # Obtener coordenadas
    lat = request.args.get('lat', type=float)
    lng = request.args.get('lng', type=float)
    radius = request.args.get('radius', 5.0, type=float)
    
    if lat is None or lng is None:
        return jsonify({'error': 'Se requieren coordenadas lat y lng'}), 400
    
    # Validar rango de radio
    radius = max(0.1, min(radius, 50.0))  # Entre 0.1 y 50 km
    
    # Filtros adicionales
    ciudad = request.args.get('ciudad', type=str)
    provincia = request.args.get('provincia', type=str)
    tags = request.args.getlist('tags[]')
    estado = request.args.get('estado', type=str)
    ordenar_por = request.args.get('ordenar_por', 'distancia', type=str)
    direccion = request.args.get('direccion', 'asc', type=str)
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 25, type=int)
    
    # Buscar sitios cercanos
    sitios, total, total_paginas = Sitio.search_nearby(
        lat=lat,
        lng=lng,
        radius_km=radius,
        ciudad=ciudad,
        provincia=provincia,
        tags=[int(t) for t in tags if t.isdigit()] if tags else None,
        estado=estado,
        ordenar_por=ordenar_por,
        direccion=direccion,
        page=page,
        per_page=per_page
    )
    
    return jsonify({
        'sitios': [s.to_dict() for s in sitios],
        'total': total,
        'page': page,
        'per_page': per_page,
        'total_paginas': total_paginas,
        'search_center': {'lat': lat, 'lng': lng},
        'radius_km': radius
    })