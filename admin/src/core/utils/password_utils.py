"""
Utilidades para el manejo seguro de contraseñas.
"""

from werkzeug.security import generate_password_hash, check_password_hash


def hash_password(password: str) -> str:
    """
    Genera un hash seguro de la contraseña.
    
    Args:
        password (str): La contraseña en texto plano
        
    Returns:
        str: La contraseña hasheada
    """
    return generate_password_hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verifica si la contraseña en texto plano coincide con el hash.
    
    Args:
        password (str): La contraseña en texto plano a verificar
        password_hash (str): El hash almacenado de la contraseña
        
    Returns:
        bool: True si la contraseña es correcta, False en caso contrario
    """
    return check_password_hash(password_hash, password)