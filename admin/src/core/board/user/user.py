from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from ...database import Base, db
from .role import Role
from types import Self
from .role import RoleEnum
from typing import Optional

class UserRegistration():
    email: str
    nombre: str
    apellido: str
    password: str

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(unique=True, nullable=False)
    lastname: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    active: Mapped[bool] = mapped_column(default=True, nullable=False)
    system_admin: Mapped[bool] = mapped_column(default=False, nullable=False)

    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    role: Mapped["Role"] = relationship("Role")  # relación unidireccional

    def __repr__(self):
        role_name = self.role.name.value if self.role else None
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}', role={role_name})>"

    @classmethod
    def from_registration(cls,user_data:UserRegistration,role:RoleEnum) -> Self:
        role_id = Role.find_by_name(role.value).id
        cls.check_not_exists_mail(user_data.email)

        user = cls(
            email=user_data.email,
            nombre=user_data.nombre,
            apellido=user_data.apellido,
            #Hashear la password#
            password=user_data.password,
            role_id=role_id,
            active=True,
            system_admin=False
        )
        
        return user.save()
    
    @classmethod
    def find_by_active(cls,active:bool) -> list[Self]:
        return cls.query.filter_by(active=active).all()

    @classmethod
    def find_by_email(cls,email:str) -> Optional[Self]:
        return cls.query.filter_by(email=email).first()

    @classmethod
    def find_by_role_name(cls,role:RoleEnum) -> list[Self]:
        return cls.query.join(Role).filter(Role.name == role.value).all()

    @classmethod
    def exists_by_email(cls,email:str) -> bool:
        if(cls.find_by_email(email=email)):
            return True
        else:
            return False
        
    @classmethod 
    def check_not_exists_mail(cls,email:str):
        if(cls.exists_by_email(email)):
            raise ValueError(f"El email {email} ya esta registrado")
        
    @classmethod
    def get_all(cls) -> list[Self]:
        return cls.query.all()

    @classmethod
    def delete_by_email(cls,email:str) -> bool:
        user = cls.find_by_email(email)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False


