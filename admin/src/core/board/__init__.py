from src.core.database import db
from .user import User
from .user import UserRegistration
from .role import RoleEnum, Role
from .permissions import Permission, PermissionEnum

def list_users():
    users = db.session.query(User).all()
    return users

def create_user(user_data:UserRegistration, role:RoleEnum):
    return User.from_registration(user_data, role)

def create_default_roles():
    for role_name in RoleEnum:
        if not db.session.query(Role).filter_by(name=role_name.value).first():
            role = Role(name=role_name.value)
            db.session.add(role)
    db.session.commit()

def assign_all_permissions_to_admin():
    """
    Asigna todos los permisos definidos en PermissionEnum al rol 'admin'.
    No crea roles ni permisos, solo los asocia si existen.
    """
    admin_role = db.session.query(Role).filter_by(name="admin").first()
    if not admin_role:
        print("[WARN] No existe el rol 'admin'. Ejecute create_default_roles() primero.")
        return

    existing_permissions = {p.name for p in admin_role.permissions}

    for perm_enum in PermissionEnum:
        if perm_enum.value not in existing_permissions:
            permission = db.session.query(Permission).filter_by(name=perm_enum.value).first()
            if permission:
                admin_role.permissions.append(permission)

    db.session.commit()
    print(f"[OK] Asignados todos los permisos ({len(PermissionEnum)}) al rol 'admin'")