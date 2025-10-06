def is_authenticated(session) -> bool:
    return session.get("user_id") is not None