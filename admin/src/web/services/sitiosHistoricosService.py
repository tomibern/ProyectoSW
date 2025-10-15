from ...core.board.sitiosHistoricos import SitiosHistoricos
from ...core.board.tag import Tag
from ...core.database import db
import math
from datetime import datetime
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import joinedload
from geoalchemy2.shape import to_shape
import pandas as pd
from io import BytesIO
from datetime import datetime
from src.core.board.siteModifications.siteModifications import SiteModifications, ActionType
from flask import session
from sqlalchemy import or_

CANTIDAD_POR_PAGINA = 25

class SitiosHistoricosService:

    # ALTA DE UN SITIO HISTORICO
    def crear(data: dict) -> SitiosHistoricos:
        errores = []

        # Validaciones básicas
        if not data.get("name") or len(data["name"].strip()) < 3:
            errores.append("El nombre del sitio debe tener al menos 3 caracteres.")

        if not data.get("descripcionBreve"):
            errores.append("La descripción breve es obligatoria.")

        if not data.get("descripcionCompleta"):
            errores.append("La descripción completa es obligatoria.")

        if not data.get("ciudad"):
            errores.append("La ciudad es obligatoria.")

        if not data.get("provincia"):
            errores.append("La provincia es obligatoria.")

        if not data.get("ubicacionGeo"):
            errores.append("La ubicación geográfica es obligatoria.")

        if data.get("estadoConservacion") not in ["BUENO", "REGULAR", "MALO"]:
            errores.append("El estado de conservación debe ser BUENO, REGULAR o MALO.")

        try:
            año = int(data.get("añoInaguracion", 0))
            if año < 1000 or año > datetime.now().year:
                errores.append("El año de inauguración debe ser válido.")
        except ValueError:
            errores.append("El año de inauguración debe ser un número.")

        if not data.get("categoria"):
            errores.append("La categoría es obligatoria.")

        if "isVisible" not in data:
            errores.append("Debe indicar si el sitio es visible al público.")

        # Si hay errores, lanzamos excepción
        if errores:
            raise ValueError("Errores de validación: " + "; ".join(errores))

        # Crear el objeto
        try:
            sitio = SitiosHistoricos(**data)
            db.session.add(sitio)
            db.session.commit()

            # Registrar modificación automática
            modificacion = SiteModifications(
                site_id=sitio.id,
                user_id=session.get("user_id"),
                action=ActionType.CREACION.value
            )
            db.session.add(modificacion)
            db.session.commit()

            return sitio
        except IntegrityError as e:
            db.session.rollback()
            raise ValueError("Error al guardar en la base de datos: " + str(e.orig))


    # OBTENGO TODOS LOS SITIOS HISTORICOS
    def obtener_todos() -> list[SitiosHistoricos]:
        # return db.session.query(SitiosHistoricos).filter(SitiosHistoricos.isVisible.is_(True)).options(joinedload(SitiosHistoricos.tags)).all()
        return db.session.query(SitiosHistoricos).filter(SitiosHistoricos.borrado.is_(False)).options(joinedload(SitiosHistoricos.tags)).all()


    # OBTENER POR ID
    def obtener_por_id(id: int) -> SitiosHistoricos:
        return db.session.query(SitiosHistoricos).get(id)


    # ACTUALIZAR UN SITIO HISTORICO
    def actualizar(id, datos):
        sitio = SitiosHistoricosService.obtener_por_id(id)
        for clave, valor in datos.items():
            setattr(sitio, clave, valor)
        db.session.commit()

        # Registrar modificación automática
        modificacion = SiteModifications(
            site_id=id,
            user_id=session.get("user_id"),
            action=ActionType.EDICION.value
        )
        db.session.add(modificacion)
        db.session.commit()


    # ELIMINAR UN SITIO HISTORICO
    def eliminar(id: int) -> bool:
        sitio = SitiosHistoricosService.obtener_por_id(id)

        if not sitio:
            return False

        # Registrar modificación antes de borrar
        modificacion = SiteModifications(
            site_id=id,
            user_id=session.get("user_id"),
            action=ActionType.ELIMINACION.value
        )
        db.session.add(modificacion)

        # Limpiar referencias a tags
        sitio.tags.clear()

        # Marcar como borrado
        sitio.borrado = True

        db.session.commit()
        return True


    # BUSQUEDA CON FILTROS Y PAGINACION
    def buscar_sitios(filtros, orden="fechaDeRegistro", direccion="asc", pagina=1, cant_por_pagina=CANTIDAD_POR_PAGINA):
        query = db.session.query(SitiosHistoricos).filter(SitiosHistoricos.borrado.is_(False))

        # Filtros combinables, si tienen un valor se agregan a la query.
        if filtros.get("ciudad"):
            query = query.filter(SitiosHistoricos.ciudad.ilike(f"%{filtros['ciudad']}%"))
        if filtros.get("provincia"):
            query = query.filter(SitiosHistoricos.provincia == filtros["provincia"])
        if filtros.get("estadoConservacion"):
            query = query.filter(SitiosHistoricos.estadoConservacion == filtros["estadoConservacion"])
        if filtros.get("isVisible") == "true":
            query = query.filter(SitiosHistoricos.isVisible == True)
        if filtros.get("texto"):
            texto = filtros["texto"]
            query = query.filter(
            or_(
                SitiosHistoricos.name.ilike(f"%{texto}%"),
                SitiosHistoricos.descripcionBreve.ilike(f"%{texto}%")
            )
        )
        if filtros.get("fechaDesde"):
            query = query.filter(SitiosHistoricos.fechaDeRegistro >= filtros["fechaDesde"])
        if filtros.get("fechaHasta"):
            query = query.filter(SitiosHistoricos.fechaDeRegistro <= filtros["fechaHasta"])
        if filtros.get("tags"):
            tag_id = filtros["tags"]
            if isinstance(tag_id, list):
                tag_id = tag_id[0] 
            query = query.join(SitiosHistoricos.tags).filter(Tag.id == int(tag_id))


        # Orden
        columna = getattr(SitiosHistoricos, orden, SitiosHistoricos.fechaDeRegistro)
        if direccion == "desc":
            columna = columna.desc()
        query = query.order_by(columna)

        # Paginación
        total = query.count()
        resultados = query.offset((pagina - 1) * cant_por_pagina).limit(cant_por_pagina).all()
        total_paginas = math.ceil(total / cant_por_pagina)

        return resultados, total, total_paginas

    # EXPORTAR A CSV
    def exportar_a_csv(filtros: dict, orden: str, direccion: str) -> BytesIO:
        sitios, total, _ = SitiosHistoricosService.buscar_sitios(filtros, orden, direccion)
        print(total)
        if not sitios or total == 0:
            raise ValueError("No hay datos para exportar.")

        data = []
        for sitio in sitios:
            # tags = ", ".join([tag.nombre for tag in sitio.tags]) if hasattr(sitio, "tags") else ""
            punto = to_shape(sitio.ubicacionGeo)
            lat = punto.y
            lon = punto.x

            data.append({
                "ID": sitio.id,
                "Nombre": sitio.name,
                "Descripción breve": sitio.descripcionBreve,
                "Ciudad": sitio.ciudad,
                "Provincia": sitio.provincia,
                "Estado de conservación": sitio.estadoConservacion,
                "Fecha de registro": sitio.fechaDeRegistro.strftime("%Y-%m-%d %H:%M:%S"),
                "Ubicación geográfica": f"({lat} ; {lon})",
                "Tags": [tag.nombre for tag in sitio.tags] if sitio.tags else []
                # "Tags": tags
            })

        df = pd.DataFrame(data)
        buffer = BytesIO()
        df.to_csv(buffer, index=False, encoding="utf-8", sep=",")
        buffer.seek(0)
        return buffer
    
    # OBTENER HISTORIAL DE MODIFICACIONES DE UN SITIO
    def obtener_historial(site_id: int, page=1, cant_por_pagina=CANTIDAD_POR_PAGINA):
        query = db.session.query(SiteModifications).filter(SiteModifications.site_id == site_id).order_by(SiteModifications.date.desc())
        total = query.count()
        resultados = query.offset((page - 1) * cant_por_pagina).limit(cant_por_pagina).all()
        total_paginas = math.ceil(total / cant_por_pagina)
        return resultados, total, total_paginas
    
    # ACTUALIZAR TAGS DE UN SITIO
    @staticmethod
    def actualizar_tags(site_id: int, tag_ids: list):
        from ...core.board.tag import Tag
        
        sitio = db.session.get(SitiosHistoricos, site_id)
        if not sitio:
            raise ValueError("Sitio no encontrado")
        
        # Limpiar tags actuales
        sitio.tags.clear()
        
        # Agregar nuevos tags
        if tag_ids:
            for tag_id in tag_ids:
                if tag_id:  # Verificar que no sea vacío
                    tag = db.session.get(Tag, int(tag_id))
                    if tag:
                        sitio.tags.append(tag)
        
        db.session.commit()