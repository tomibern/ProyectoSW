from flask import Blueprint, render_template, request, redirect, url_for, flash
from ..services.sitiosHistoricosService import SitiosHistoricosService
from ...core.database import db

bp = Blueprint('sitios-historicos', __name__, url_prefix='/sitiosHistoricos')


@bp.route('/')
def gestion_sitios():
    sitios = SitiosHistoricosService.obtener_todos()
    return render_template('sitiosHistoricos/home.html', sitios=sitios)

@bp.route('/registrar')
def registrar_sitio():
    return render_template('sitiosHistoricos/register.html')

@bp.route('/editar/<int:id>')
def editar_sitio(id):
    # sitio = Sitio.query.get_or_404(id)
    # return render_template('sitiosHistoricos/edit.html', sitio=sitio)
    return render_template('sitiosHistoricos/edit.html')

# @bp.route('/exportar_excel')
# def exportar_excel():
#     pass
