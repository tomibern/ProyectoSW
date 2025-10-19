from flask import url_for, current_app



def avatar_url(avatar):
    """Genera la URL del avatar de un usuario."""
    if avatar is None:
        return default_avatar_url(current_app.config)

    client = current_app.storage
    return client.presigned_get_object(
        bucket_name=current_app.config['MINIO_BUCKET'],
        object_name=avatar,
    )


def default_avatar_url(config):
    """Genera la URL del avatar por defecto."""
    protocol = 'https' if config.get('MINIO_SECURE', False) else 'http'
    return f"{protocol}://{config['MINIO_SERVER']}/{config['MINIO_BUCKET']}/public/default.png"