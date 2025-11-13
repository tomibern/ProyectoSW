from minio import Minio
from flask import current_app

def get_minio_client():
    """Devuelve una instancia configurada del cliente MinIO."""
    cfg = current_app.config
    client = Minio(
        cfg["MINIO_SERVER"],
        access_key=cfg["MINIO_ACCESS_KEY"],
        secret_key=cfg["MINIO_SECRET_KEY"],
        secure=cfg["MINIO_SECURE"]
    )
    bucket = cfg["MINIO_BUCKET"]
    # Crea el bucket si no existe (solo la primera vez)
    if not client.bucket_exists(bucket):
        client.make_bucket(bucket)
    return client
