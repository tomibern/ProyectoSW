from ...core.board.sitiosHistoricos import SitiosHistoricos
from ...core.database import db
import math
from datetime import datetime
from sqlalchemy.exc import IntegrityError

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
            return sitio
        except IntegrityError as e:
            db.session.rollback()
            raise ValueError("Error al guardar en la base de datos: " + str(e.orig))


    # OBTENGO TODOS LOS SITIOS HISTORICOS
    
    def obtener_todos() -> list[SitiosHistoricos]:
        return db.session.query(SitiosHistoricos).all()

    
    def obtener_por_id(id: int) -> SitiosHistoricos:
        return db.session.query(SitiosHistoricos).get(id)

     
    def actualizar(id: int, data: dict) -> SitiosHistoricos:
        sitio = SitiosHistoricosService.obtener_por_id(id)
        for key, value in data.items():
            setattr(sitio, key, value)
        db.session.commit()
        return sitio

    
    def eliminar(id: int) -> bool:
        sitio = SitiosHistoricos.query.get_or_404(id)
        db.session.delete(sitio)
        db.session.commit()
        return True
    
    
    def buscar_sitios(filtros, orden="fechaDeRegistro", direccion="asc", pagina=1, cant_por_pagina= 25):
        query = db.session.query(SitiosHistoricos)

        # Filtros combinables, si tienen un valor se agregan a la query.
        if filtros.get("ciudad"):
            query = query.filter(SitiosHistoricos.ciudad.ilike(f"%{filtros['ciudad']}%"))
        if filtros.get("provincia"):
            query = query.filter(SitiosHistoricos.provincia == filtros["provincia"])
        if filtros.get("estadoConservacion"):
            query = query.filter(SitiosHistoricos.estadoConservacion == filtros["estadoConservacion"])
        if filtros.get("isVisible") == "true":
            query = query.filter(SitiosHistoricos.isVisible == True)
        # if filtros.get("texto"):
        #     texto = filtros["texto"]
        #     query = query.filter((
        #         SitiosHistoricos.name.contains(f"%{texto}%"),
        #         SitiosHistoricos.descripcionBreve.contains(f"%{texto}%")
        #     ))
        if filtros.get("fechaDesde"):
            query = query.filter(SitiosHistoricos.fechaDeRegistro >= filtros["fechaDesde"])
        if filtros.get("fechaHasta"):
            query = query.filter(SitiosHistoricos.fechaDeRegistro <= filtros["fechaHasta"])
        # if filtros.get("tags"):
        #     query = query.join(SitiosHistoricos.tags).filter(
        #         SitiosHistoricos.tags.any(Tag.id.in_(filtros["tags"]))
        #     )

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

def actualizar(id, datos):
    sitio = SitiosHistoricosService.obtener_por_id(id)
    for clave, valor in datos.items():
        setattr(sitio, clave, valor)
    db.session.commit()
