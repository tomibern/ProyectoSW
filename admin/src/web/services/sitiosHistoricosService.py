from ...core.board.sitiosHistoricos import SitiosHistoricos
from ...core.database import db
import math

CANTIDAD_POR_PAGINA = 25

class SitiosHistoricosService:

    # ALTA DE UN SITIO HISTORICO
    @staticmethod
    def crear(data: dict) -> SitiosHistoricos:
        sitio = SitiosHistoricos(**data)
        db.session.add(sitio)
        db.session.commit()
        return sitio

    # OBTENGO TODOS LOS SITIOS HISTORICOS
    @staticmethod
    def obtener_todos() -> list[SitiosHistoricos]:
        return db.session.query(SitiosHistoricos).all()

    @staticmethod
    def obtener_por_id(id: int) -> SitiosHistoricos:
        return db.session.query(SitiosHistoricos).get(id)

    # @staticmethod
    def actualizar(id: int, data: dict) -> SitiosHistoricos:
        sitio = SitiosHistoricos.query.get_or_404(id)
        for key, value in data.items():
            setattr(sitio, key, value)
        db.session.commit()
        return sitio

    # @staticmethod
    # def eliminar(id: int) -> bool:
    #     sitio = SitiosHistoricos.query.get_or_404(id)
    #     db.session.delete(sitio)
    #     db.session.commit()
    #     return True
    
    @staticmethod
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
