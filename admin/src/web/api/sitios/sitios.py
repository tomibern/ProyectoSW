# admin/web/api/sitios.py
from flask import Blueprint, jsonify
from src.core.board.sitiosHistoricos import SitiosHistoricos as Sitio
from src.core.database import db 

sitios_api = Blueprint('sitios_api', __name__)

@sitios_api.route('/sitios', methods=['GET'])
def obtener_sitios():
    sitios = db.session.query(Sitio).all()
    return jsonify([s.to_dict() for s in sitios])
