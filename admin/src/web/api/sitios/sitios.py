# admin/web/api/sitios.py
from flask import Blueprint, jsonify
from src.core.board.sitiosHistoricos import Sitio

sitios_api = Blueprint('sitios_api', __name__)

@sitios_api.route('/sitios', methods=['GET'])
def obtener_sitios():
    sitios = Sitio.query.all()
    return jsonify([s.to_dict() for s in sitios])
