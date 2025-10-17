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

    # --- Roles ---
    ROLE_ASSIGN = "role_assign"
    ROLE_UNASSIGN = "role_unassign"
    USER_BLOCK = "user_block"
    USER_UNBLOCK = "user_unblock"

    # --- Sitios históricos ---
    SITE_CREATE = "site_create"
    SITE_READ = "site_read"
    SITE_UPDATE = "site_update"
    SITE_DELETE = "site_delete"

    # --- Tags ---
    TAG_CREATE = "tag_create"
    TAG_READ = "tag_read"
    TAG_UPDATE = "tag_update"
    TAG_DELETE = "tag_delete"

    # --- Reseñas ---
    REVIEW_READ = "review_read"
    REVIEW_UPDATE = "review_update"   # aprobar/rechazar
    REVIEW_DELETE = "review_delete"

    # --- Exportaciones ---
    EXPORT_READ = "export_read"     # permiso para generar/leer exportaciones

    # --- Feature Flags (configuración del sistema) ---
    FEATURE_FLAG_READ = "feature_flag_read"
    FEATURE_FLAG_UPDATE = "feature_flag_update"

    # --- Historial de modificaciones ---
    HISTORY_READ = "history_read"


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
                to_add.append(Permission(name=perm.value))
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
    print(f"Checking permission '{permission_name}' for role '{self.name}'")
    return self.permissions.filter(Permission.name == permission_name).count() > 0

Role.add_permission = add_permission
Role.remove_permission = remove_permission
Role.has_permission = has_permission
