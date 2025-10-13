from sqlalchemy import Table, Column, ForeignKey
from src.core.database import Base

sitio_tag_association = Table(
    'sitio_tag',
    Base.metadata,
    Column('sitio_id', ForeignKey('sitiosHistoricos.id'), primary_key=True),
    Column('tag_id', ForeignKey('tags.id'), primary_key=True)
)
