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
from src.web.extensions.minio_client import get_minio_client
from src.core.board.imagenes_sitio import imagenes_sitio as ImagenSitio
from flask import current_app
import uuid
from src.core.database import db
import os

bp = Blueprint('sitios-historicos', __name__, url_prefix='/sitiosHistoricos')


@bp.route('/busqueda', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_READ)
def busqueda_sitios():
    tags = Tag.get_all()
    return render_template('sitiosHistoricos/busqueda.html', tags=tags)


@bp.route('/registrar', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_CREATE)
def registrar_sitio():
    all_tags = Tag.get_all()
    return render_template('sitiosHistoricos/register.html', all_tags=all_tags)


@bp.route('/exportarCSV')
@login_required
@check(PermissionEnum.EXPORT_READ)
def exportar_csv():

    filtros = request.args.to_dict()
    # print("Filtros recibidos para exportar:", filtros)

    orden = request.args.get("orden", "fechaDeRegistro")
    direccion = request.args.get("direccion", "asc")

    try:
        buffer = SitiosHistoricosService.exportar_a_csv(filtros, orden, direccion)
        fecha = datetime.now().strftime("%d-%m-%Y")
        filename = f"sitios_{fecha}.csv"

        return send_file(
            buffer,
            mimetype="text/csv",
            as_attachment=True,
            download_name=filename
        )
    except ValueError as e:
        flash(str(e), "warning")
        return redirect(request.referrer or url_for('sitios-historicos.listar_sitios'))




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
            "lon": punto.x,
            "tags": [tag.nombre for tag in sitio.tags] if sitio.tags else []
        })
    return render_template('sitiosHistoricos/lista-sitios.html', resultados=resultados, )

@bp.route('/buscar', methods=['GET'])
def buscar():
    filtros = request.args.to_dict(flat=False)
    # print("Filtros recibidos para exportar:", filtros)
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
            "lon": punto.x,
            "tags": [tag.nombre for tag in sitio.tags] if sitio.tags else []    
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
    all_tags = Tag.get_all()
    punto = to_shape(sitio.ubicacionGeo)
    lat = punto.y
    lon = punto.x

    if sitio.tags is None:
        sitio.tags = []
        
    return render_template('sitiosHistoricos/edit.html', sitio=sitio, all_tags=all_tags, lat=lat, lon=lon)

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

    # Obtener tags seleccionados
    tag_ids = request.form.getlist("tags")
    
    SitiosHistoricosService.actualizar(id, datos)
    SitiosHistoricosService.actualizar_tags(id, tag_ids)
    flash("Sitio actualizado correctamente", "success")
    return redirect(url_for('sitios-historicos.detalle_sitio', id=id))

@bp.route('/registrar', methods=['POST'])
@login_required
@check(PermissionEnum.SITE_CREATE)
def guardar_sitio():
    try:
        # Obtener tags seleccionados
        tag_ids = request.form.getlist("tags")
        
        # Crear diccionario de datos SIN incluir los tags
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

        # Crear el sitio
        sitio = SitiosHistoricosService.crear(datos)
        
        # Asociar tags al sitio creado
        if tag_ids:
            SitiosHistoricosService.actualizar_tags(sitio.id, tag_ids)
        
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

@bp.route('/eliminar/<int:id>', methods=['POST'])
@login_required
@check(PermissionEnum.SITE_DELETE)
def eliminar_sitio(id):
    try:
        SitiosHistoricosService.eliminar(id)
        flash("Sitio eliminado correctamente", "success")
    except Exception as e:
        flash(f"Error al eliminar el sitio: {str(e)}", "danger")
    return redirect(url_for('sitios-historicos.listar_sitios'))


ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp"}
MAX_FILE_SIZE_MB = 5
MAX_IMAGES_PER_SITE = 10

def allowed_file(filename):
    ext = filename.rsplit(".", 1)[-1].lower()
    return ext in ALLOWED_EXTENSIONS


@bp.route('/agregar_imagen/<int:id>', methods=['GET', 'POST'])
@login_required
@check(PermissionEnum.SITE_UPDATE)
def agregar_imagen(id):
    sitio = SitiosHistoricosService.obtener_por_id(id)
    if not sitio:
        flash("Sitio no encontrado", "danger")
        return redirect(url_for('sitios-historicos.listar_sitios'))

    if request.method == 'GET':
        return render_template('sitiosHistoricos/agregar_imagen.html', sitio=sitio)

    # POST
    file = request.files.get("imagen")
    titulo = request.form.get("titulo", "").strip()
    descripcion = request.form.get("descripcion", "").strip()

    # Validaciones básicas
    if not file or not titulo or not descripcion:
        flash("Todos los campos son obligatorios", "danger")
        return redirect(request.url)

    if not allowed_file(file.filename):
        flash("Formato no permitido. Solo JPG, PNG o WEBP", "danger")
        return redirect(request.url)

    file.seek(0, os.SEEK_END)
    size_mb = file.tell() / (1024 * 1024)
    file.seek(0)
    if size_mb > MAX_FILE_SIZE_MB:
        flash("El archivo supera los 5 MB", "danger")
        return redirect(request.url)

   # Validar límite de imágenes
    imagenes_actuales = db.session.query(ImagenSitio).filter_by(sitio_id=id).count()
    if imagenes_actuales >= MAX_IMAGES_PER_SITE:
        flash(f"Ya alcanzaste el límite de {MAX_IMAGES_PER_SITE} imágenes para este sitio")

        return redirect(request.url)

    # Subida a MinIO
    minio_client = get_minio_client()
    bucket = current_app.config["MINIO_BUCKET"]

    # Nombre único para evitar conflictos
    folder = current_app.config.get("MINIO_UPLOAD_FOLDER", "public")
    nombre_archivo = f"{folder}/{uuid.uuid4()}_{file.filename}"

    # Subir a MinIO
    minio_client.put_object(
        bucket_name=bucket,
        object_name=nombre_archivo,
        data=file.stream,
        length=-1,
        part_size=10 * 1024 * 1024,
        content_type=file.content_type
    )

    # Construir la URL pública 
    url_imagen = f"http://{current_app.config['MINIO_SERVER']}/{bucket}/public/{nombre_archivo}"

    nueva_imagen = ImagenSitio(
        sitio_id=id,
        titulo=titulo,
        url_imagen=url_imagen,
        descripcion=descripcion
    )
    db.session.add(nueva_imagen)
    db.session.commit()

    return redirect(url_for("sitios-historicos.detalle_sitio", id=id))

@bp.route('/listado_imagenes/<int:id>', methods=['GET'])
@login_required
@check(PermissionEnum.SITE_READ)
def listado_imagenes(id):
    imagenes = db.session.query(ImagenSitio).filter_by(sitio_id=id).all()
    sitio = SitiosHistoricosService.obtener_por_id(id)
    portada_id = sitio.portada_id if sitio else None
    return render_template('sitiosHistoricos/listado_imagenes.html', imagenes=imagenes, sitio=sitio, portada_id=portada_id)

@bp.route('/elegir_portada/<int:id_sitio>/<int:id_imagen>', methods=['POST'])
@login_required
@check(PermissionEnum.SITE_UPDATE)
def elegir_portada(id_sitio, id_imagen):
    sitio = SitiosHistoricosService.obtener_por_id(id_sitio)
    if not sitio:
        flash("Sitio no encontrado")
        return redirect(url_for('sitios-historicos.listar_sitios'))

    # Validar que la imagen pertenece al sitio
    imagen = db.session.query(ImagenSitio).filter_by(id=id_imagen, sitio_id=id_sitio).first()
    if not imagen:
        flash("Imagen no válida para este sitio")
        return redirect(url_for('sitios-historicos.listado_imagenes', id=id_sitio))

    sitio.portada_id = imagen.id
    db.session.commit()
    flash("Portada actualizada correctamente")
    return redirect(url_for('sitios-historicos.listado_imagenes', id=id_sitio))

@bp.route('/eliminar_imagen/<int:id_sitio>/<int:id_imagen>', methods=['POST'])
@login_required
@check(PermissionEnum.SITE_UPDATE)
def eliminar_imagen(id_sitio, id_imagen):
    imagen = db.session.query(ImagenSitio).filter_by(id=id_imagen, sitio_id=id_sitio).first()
    if not imagen:
        flash("Imagen no encontrada")
        return redirect(url_for('sitios-historicos.listado_imagenes', id=id_sitio))

    db.session.delete(imagen)
    db.session.commit()
    flash("Imagen eliminada correctamente")
    return redirect(url_for('sitios-historicos.listado_imagenes', id=id_sitio))


