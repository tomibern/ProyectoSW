from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, DateTime, String, Table
from ..database import Base, db
from .role import Role
from typing import Self, Optional
from .role import RoleEnum
from datetime import datetime
from ..utils import hash_password, verify_password
from .sitiosHistoricos import SitiosHistoricos

class UserRegistration():
    email: str
    name: str
    lastaname: str
    password: str

user_favorites = Table(
    "user_favorites",
    Base.metadata,
    mapped_column("user_id", ForeignKey("users.id"), primary_key=True),
    mapped_column("sitio_id", ForeignKey("sitiosHistoricos.id"), primary_key=True)
)
class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(nullable=False)
    lastname: Mapped[str] = mapped_column(nullable=False)
    email: Mapped[str] = mapped_column(unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(nullable=False)
    active: Mapped[bool] = mapped_column(default=True, nullable=False)
    system_admin: Mapped[bool] = mapped_column(default=False, nullable=False)
    fecha_creacion: Mapped[datetime] = mapped_column(DateTime, default=datetime.now(), nullable=False)
    role_id: Mapped[int] = mapped_column(ForeignKey("roles.id"), nullable=False)
    # role: Mapped["Role"] = relationship("Role")  # relación unidireccional
    role: Mapped[Role] = relationship(Role)
    block :Mapped[bool] = mapped_column(default=False, nullable=False)
    avatar: Mapped[str] = mapped_column(String(255), nullable=True)

    def __repr__(self):
        role_name = self.role.name if self.role else None
        return f"<User(id={self.id}, name='{self.name}', email='{self.email}', role={role_name})>"

    def check_password(self, password: str) -> bool:
        """
        Verifica si la contraseña proporcionada coincide con el hash almacenado.
        
        Args:
            password (str): La contraseña en texto plano a verificar
            
        Returns:
            bool: True si la contraseña es correcta, False en caso contrario
        """
        return verify_password(password, self.password_hash)

    def save(self) -> Self:
        db.session.add(self)
        db.session.commit()
        return self
    
    def to_dict(self):
        return {
        "id": self.id,
        "name": self.name,
        "email": self.email,
        #Se necesitan los to_dict para que funcione en json
    }

    @classmethod
    def from_registration(cls,user_data:UserRegistration,role:RoleEnum) -> Self:
        role_id = Role.find_by_name(role).id
        cls.check_not_exists_mail(user_data.email)

        user = cls(
            email=user_data.email,
            name=user_data.name,
            lastname=user_data.lastaname,
            password_hash=hash_password(user_data.password),  # Ahora hashea la contraseña
            role_id=role_id,
            active=True,
            system_admin=False
        )
        
        return user.save()
    
    @classmethod
    def find_by_active(cls,active:bool) -> list[Self]:
        return db.session.query(cls).filter_by(active=active).all()

    @classmethod
    def find_by_email(cls,email:str) -> Optional[Self]:
        return db.session.query(cls).filter_by(email=email).first()

    @classmethod
    def find_by_role_name(cls,role:RoleEnum) -> list[Self]:
        return db.session.query(cls).join(Role).filter(Role.name == role.value).all()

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
        return db.session.query(cls).all()

    @classmethod
    def find_by_id(cls, user_id: int) -> Optional[Self]:
        """
        Busca un usuario por su ID.
        
        Args:
            user_id (int): El ID del usuario a buscar
            
        Returns:
            Optional[User]: El usuario encontrado o None si no existe
        """
        return db.session.query(cls).filter_by(id=user_id).first()

    def update(self, **kwargs) -> Self:
        """
        Actualiza los campos del usuario.
        
        Args:
            **kwargs: Campos a actualizar
            
        Returns:
            Self: La instancia del usuario actualizado
        """
        for key, value in kwargs.items():
            if hasattr(self, key):
                # Si es contraseña, hashearla
                if key == 'password' and value:
                    setattr(self, 'password_hash', hash_password(value))
                elif key != 'password':  # No actualizar campo 'password' directamente
                    setattr(self, key, value)
        
        db.session.commit()
        return self

    @classmethod
    def delete_by_id(cls, user_id: int) -> bool:
        """
        Elimina un usuario por su ID.
        
        Args:
            user_id (int): El ID del usuario a eliminar
            
        Returns:
            bool: True si se eliminó correctamente, False si no existe
        """
        user = cls.find_by_id(user_id)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False

    @classmethod
    def delete_by_email(cls,email:str) -> bool:
        user = cls.find_by_email(email)
        if user:
            db.session.delete(user)
            db.session.commit()
            return True
        return False
    
    @classmethod
    def has_permission(cls, user_id: int, permission_name: str) -> bool:
        """
        Verifica si un usuario tiene un permiso específico a través de su rol.
        """
        user = cls.find_by_id(user_id)
        if not user or user.block:
            return False
        # Si el usuario es admin, tiene todos los permisos
        if user.role and user.role.name == RoleEnum.ADMIN:
            return True
        # Verifica el permiso por el rol
        if user.role:
            return user.role.has_permission(permission_name)
        return False
    
    
    """"    Indica si el usuario es administrador del sistema."""
    def is_system_admin(self) -> bool:
        return self.system_admin
