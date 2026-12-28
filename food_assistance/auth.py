from functools import wraps
import jwt
from flask import request, current_app, g


def login_required(role=None):
    def decorator(view):
        @wraps(view)
        def wrapper(*args, **kwargs):
            header = request.headers.get("Authorization", "")
            if not header.startswith("Bearer "):
                return {"error": "missing token"}, 401

            try:
                payload = jwt.decode(
                    header[7:],
                    current_app.config["JWT_SECRET"],
                    algorithms=["HS256"],
                )
            except jwt.InvalidTokenError:
                return {"error": "invalid or expired token"}, 401

            if role and payload.get("role") != role:
                return {"error": "not allowed"}, 403

            g.user_id = int(payload["sub"])

            return view(*args, **kwargs)

        return wrapper

    return decorator
