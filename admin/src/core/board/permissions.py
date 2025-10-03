
from enum import Enum
from sqlalchemy import String, Integer, ForeignKey, Table
from sqlalchemy.orm import Mapped, mapped_column, relationship, backref
from src.core.database import Base, db
from sqlalchemy import Column

class PermissionEnum(str, Enum):
    USER_INDEX = "user_index"
    USER_NEW = "user_new"
    USER_UPDATE = "user_update"
    USER_DESTROY = "user_destroy"
    USER_SHOW = "user_show"


role_permission = Table(
    "role_permission",
    Base.metadata,
    Column("role_id", Integer, ForeignKey("roles.id"), primary_key=True),
    Column("permission_id", Integer, ForeignKey("permissions.id"), primary_key=True)
)

class Permission(Base):
    __tablename__ = "permissions"
    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(50), unique=True, nullable=False)

    def __repr__(self):
        return f"<Permission(name={self.name})>"

    @staticmethod
    def sync_permissions(session):
        """
        Sincroniza la tabla de permisos con PermissionEnum.
        """
        existing = {p.name for p in session.query(Permission).all()}
        to_add = []
        for perm in PermissionEnum:
            if perm.value not in existing:
                to_add.append(Permission(name=perm.value, description=f"Permiso {perm.value}"))
        if to_add:
            session.add_all(to_add)
            session.commit()
            print(f"[SYNC] Se agregaron {len(to_add)} permisos nuevos.")
        else:
            print("[SYNC] Todos los permisos ya existen.")

# Relación en Role
from src.core.board.role import Role
Role.permissions = relationship(
    "Permission",
    secondary=role_permission,
    backref=backref("roles", lazy="dynamic"),
    lazy="dynamic"
)

# Métodos para gestión de permisos en Role
def add_permission(self, permission: Permission):
    if not self.permissions.filter(Permission.id == permission.id).count():
        self.permissions.append(permission)
        db.session.commit()

def remove_permission(self, permission: Permission):
    if self.permissions.filter(Permission.id == permission.id).count():
        self.permissions.remove(permission)
        db.session.commit()

def has_permission(self, permission_name: str) -> bool:
    return self.permissions.filter(Permission.name == permission_name).count() > 0

Role.add_permission = add_permission
Role.remove_permission = remove_permission
Role.has_permission = has_permission
