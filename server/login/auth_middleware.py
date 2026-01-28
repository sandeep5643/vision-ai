import jwt
from functools import wraps
from flask import request, jsonify
from config import Config

def authenticateToken(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Get token from Authorization: Bearer <token>
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            token = auth_header.split(" ")[1]

        if not token:
            return jsonify({"success": False, "message": "Token missing"}), 401

        try:
            # Decode using your exact JWT payload
            data = jwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])

            current_user = {
                "user_id": data["user_id"],
                "username": data["username"]
            }

        except jwt.ExpiredSignatureError:
            return jsonify({"success": False, "message": "Token expired"}), 401
        except jwt.InvalidTokenError:
            return jsonify({"success": False, "message": "Invalid token"}), 401

        return f(current_user, *args, **kwargs)

    return decorated
