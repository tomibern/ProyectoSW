from flask import Blueprint, render_template, request, redirect, url_for, flash,send_file
from ..services.sitiosHistoricosService import SitiosHistoricosService
from src.core.board.tag import Tag
from geoalchemy2.shape import to_shape
from shapely.geometry import Point
from urllib.parse import urlencode
from io import BytesIO
import pandas as pd
from datetime import datetime
from src.core.board.permissions import PermissionEnum
from src.web.handlers.auth  import login_required, check

bp = Blueprint('sitios-historicos', __name__, url_prefix='/sitiosHistoricos')


@bp.route('/buscar', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_READ)
def busqueda_sitios():
    tags = Tag.get_all()
    return render_template('sitiosHistoricos/busqueda.html', tags=tags)


@bp.route('/registrar', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_CREATE)
def registrar_sitio():
    sitios = SitiosHistoricosService.obtener_todos()
    return render_template('sitiosHistoricos/register.html', sitios=sitios)


@bp.route('/exportarCSV')
@login_required
@check(PermissionEnum.EXPORT_READ)
def exportar_csv():
    # if not usuario_actual.es_admin:
    #     flash("No tenés permisos para exportar datos.", "danger")
    #     return redirect(url_for('sitios-historicos.listar_sitios'))

    filtros = request.args.to_dict()
    orden = request.args.get("orden", "fechaDeRegistro")
    direccion = request.args.get("direccion", "asc")

    try:
        buffer = SitiosHistoricosService.exportar_a_csv(filtros, orden, direccion)
        fecha = datetime.now().strftime("%Y%m%d_%H%M")
        filename = f"sitios_{fecha}.csv"

        return send_file(
            buffer,
            mimetype="text/csv",
            as_attachment=True,
            download_name=filename
        )
    except ValueError as e:
        flash(str(e), "warning")
        return redirect(url_for('sitios-historicos.listar_sitios'))



@bp.route('/detalle/<int:id>', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_READ)
def detalle_sitio(id):
    sitio = SitiosHistoricosService.obtener_por_id(id)
    punto = to_shape(sitio.ubicacionGeo)
    lat = punto.y
    lon = punto.x
    return render_template('sitiosHistoricos/sitio-detalle.html', sitio=sitio, lat=lat, lon=lon)

@bp.route('/', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_READ)
def listar_sitios():
    res = SitiosHistoricosService.obtener_todos()

    resultados = []
    for sitio in res:
        punto = to_shape(sitio.ubicacionGeo)
        resultados.append({
            "id": sitio.id,
            "name": sitio.name,
            "descripcionBreve": sitio.descripcionBreve,
            "lat": punto.y,
            "lon": punto.x
        })
    return render_template('sitiosHistoricos/lista-sitios.html', resultados=resultados)

@bp.route('/buscar', methods=['GET'])
def buscar():
    filtros = request.args.to_dict(flat=False)
    filtros["page"] = [str(int(request.args.get("page", 1)) - 1)]
    query_string = urlencode(filtros, doseq=True)
    filtros = request.args.to_dict()
    page = int(request.args.get("page", 1))
    orden = request.args.get("orden", "fechaDeRegistro")
    direccion = request.args.get("direccion", "asc")

    res, total, total_paginas = SitiosHistoricosService.buscar_sitios(
        filtros, orden, direccion, page
    )

    resultados = []
    for sitio in res:
        punto = to_shape(sitio.ubicacionGeo)
        resultados.append({
            "id": sitio.id,
            "name": sitio.name,
            "descripcionBreve": sitio.descripcionBreve,
            "lat": punto.y,
            "lon": punto.x
        })

    return render_template('sitiosHistoricos/lista-sitios.html',
        resultados=resultados,
        total=total,
        page=page,
        total_paginas=total_paginas,
        # provincias=obtener_provincias(),
        # tags=obtener_tags()
    )

# UN METODO ES PARA MOSTRAR LA PLANTILLA Y EL OTRO SE ENCARGA DE EJECUTAR EL SERVICIO
@bp.route('/editar/<int:id>', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_UPDATE)
def editar_sitio(id):
    sitio = SitiosHistoricosService.obtener_por_id(id)
    punto = to_shape(sitio.ubicacionGeo)
    lat = punto.y
    lon = punto.x
    return render_template('sitiosHistoricos/edit.html', sitio=sitio , lat=lat, lon=lon)

@bp.route('/actualizar/<int:id>', methods=['POST'])
@login_required
@check(PermissionEnum.SITE_UPDATE)
def actualizar_sitio(id):
    datos = {
        "name": request.form.get("name"),
        "descripcionBreve": request.form.get("descripcionBreve"),
        "descripcionCompleta": request.form.get("descripcionCompleta"),
        "ciudad": request.form.get("ciudad"),
        "provincia": request.form.get("provincia"),
        "ubicacionGeo": request.form.get("ubicacionGeo"),
        "estadoConservacion": request.form.get("estadoConservacion"),
        "añoInaguracion": int(request.form.get("añoInaguracion")),
        "categoria": request.form.get("categoria"),
        "isVisible": request.form.get("isVisible") == "true"
    }

    SitiosHistoricosService.actualizar(id, datos)
    flash("Sitio actualizado correctamente", "success")
    return redirect(url_for('sitios-historicos.listar_sitios'))

@bp.route('/registrar', methods=['POST'])
@login_required
@check(PermissionEnum.SITE_CREATE)
def guardar_sitio():
 
    datos = {
        "name": request.form.get("name"),
        "descripcionBreve": request.form.get("descripcionBreve"),
        "descripcionCompleta": request.form.get("descripcionCompleta"),
        "ciudad": request.form.get("ciudad"),
        "provincia": request.form.get("provincia"),
        # "lat" : request.form.get("lat"),
        # "lon" : request.form.get("lon"),
        "ubicacionGeo": request.form.get("ubicacionGeo"),
        "estadoConservacion": request.form.get("estadoConservacion"),
        "añoInaguracion": int(request.form.get("añoInaguracion")),
        "categoria": request.form.get("categoria"),
        "isVisible": request.form.get("isVisible") == "true"
    }

    try:
        datos = request.form.to_dict()
        datos["añoInaguracion"] = int(datos.get("añoInaguracion", 0))
        datos["isVisible"] = datos.get("isVisible") == "true"

        SitiosHistoricosService.crear(datos)
        flash("Sitio registrado correctamente", "success")
        return redirect(url_for('sitios-historicos.listar_sitios'))

    except ValueError as e:
        flash(str(e), "danger")
        return redirect(url_for('sitios-historicos.registrar_sitio'))
    

# Muestra el historial de modificaciones de un sitio
@bp.route('/historial/<int:site_id>', methods=['GET'])
@login_required
@check(PermissionEnum.HISTORY_READ)
def historial_sitio(site_id):
    page = int(request.args.get("page", 1))
    historial, total, total_paginas = SitiosHistoricosService.obtener_historial(site_id, page)
    sitio = SitiosHistoricosService.obtener_por_id(site_id)
    return render_template(
        'sitiosHistoricos/historial.html',
        historial=historial,
        sitio=sitio,
        page=page,
        total_paginas=total_paginas
    )