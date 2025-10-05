from ...core.board.sitiosHistoricos import SitiosHistoricos
from ...core.database import db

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
        return SitiosHistoricos.query.get_or_404(id)

    # @staticmethod
    # def actualizar(id: int, data: dict) -> SitiosHistoricos:
    #     sitio = SitiosHistoricos.query.get_or_404(id)
    #     for key, value in data.items():
    #         setattr(sitio, key, value)
    #     db.session.commit()
    #     return sitio

    # @staticmethod
    # def eliminar(id: int) -> bool:
    #     sitio = SitiosHistoricos.query.get_or_404(id)
    #     db.session.delete(sitio)
    #     db.session.commit()
    #     return True
