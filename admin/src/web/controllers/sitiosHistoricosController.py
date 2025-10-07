from flask import Blueprint, render_template, request, redirect, url_for, flash
from ..services.sitiosHistoricosService import SitiosHistoricosService
# from ...core.database import db
from urllib.parse import urlencode

bp = Blueprint('sitios-historicos', __name__, url_prefix='/sitiosHistoricos')


@bp.route('/')
def busqueda_sitios():
    return render_template('sitiosHistoricos/busqueda.html')

# @bp.route('/listar_sitios')
# def gestion_sitios(sitios):
#     # sitios = SitiosHistoricosService.obtener_todos()
#     return render_template('sitiosHistoricos/lista-sitios.html', sitios=sitios)

@bp.route('/registrar')
def registrar_sitio():
    # Realizar alta del registro
    return render_template('sitiosHistoricos/register.html')

@bp.route('/exportarExcel')
def exportar_excel():
    # Realizar descarga a excel
    return render_template('sitiosHistoricos/lista-sitios.html')

@bp.route('/editar/<int:id>')
def editar_sitio(id):
    sitio = SitiosHistoricosService.obtener_por_id(id)
    return render_template('sitiosHistoricos/edit.html', sitio=sitio)

@bp.route('listar-sitios')
def listar_sitios():
    resultados = SitiosHistoricosService.obtener_todos()
    return render_template('sitiosHistoricos/lista-sitios.html')

@bp.route('/buscar')
def buscar():
    filtros = request.args.to_dict(flat=False)
    filtros["page"] = [str(int(request.args.get("page", 1)) - 1)]
    query_string = urlencode(filtros, doseq=True)
    filtros = request.args.to_dict()
    page = int(request.args.get("page", 1))
    orden = request.args.get("orden", "fechaDeRegistro")
    direccion = request.args.get("direccion", "asc")

    resultados, total, total_paginas = SitiosHistoricosService.buscar_sitios(
        filtros, orden, direccion, page
    )

    return render_template('sitiosHistoricos/lista-sitios.html',
        resultados=resultados,
        total=total,
        page=page,
        total_paginas=total_paginas,
        # provincias=obtener_provincias(),
        # tags=obtener_tags()
    )
