from sqlalchemy import Table,Column, ForeignKey
from src.core.database import Base

tag_sitio = Table(
    "tag_sitio",
    Base.metadata,
    Column('sitio_id', ForeignKey('sitiosHistoricos.id'), primary_key=True),
    Column('tag_id', ForeignKey('tags.id'), primary_key=True)
    )