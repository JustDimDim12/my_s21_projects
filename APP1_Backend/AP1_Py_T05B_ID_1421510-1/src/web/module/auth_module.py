from flask import Blueprint, request, jsonify, g
from uuid import UUID

from domain.model.game import Error
from domain.service.auth_service import AuthService
from web.model.jwt_models import JwtRequest
from domain.service.jwt_provider import JwtProvider
from web.model.signup_request import SignUpRequest
from domain.service.user_service import UserService
from web.mapper.user_mapper import WebUserMapper

def create_auth_blueprint(auth_service: AuthService, user_service: UserService, jwt_provider: JwtProvider) -> Blueprint:
    bp = Blueprint("auth", __name__)

    @bp.route("/signup", methods=["POST"])
    def signup():
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400

        login = data.get("login")
        password = data.get("password")
        if not isinstance(login, str) or not login:
            return jsonify({"error": "'login' is required and must be a non-empty string"}), 400
        if not isinstance(password, str) or not password:
            return jsonify({"error": "'password' is required and must be a non-empty string"}), 400

        req = SignUpRequest(login=login, password=password)
        success = auth_service.register(req)

        if not success:
            return jsonify({"error": "Login already taken or invalid data"}), 400

        return jsonify({"login": login}), 201

    @bp.route("/login", methods=["POST"])
    def login():
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400
        if not isinstance(data.get("login"), str) or not data.get("login"):
            return jsonify({"error": "'login' is required and must be a non-empty string"}), 400
        if not isinstance(data.get("password"), str) or not data.get("password"):
            return jsonify({"error": "'password' is required and must be a non-empty string"}), 400

        jwt_request = JwtRequest(login=data.get("login"), password=data.get("password"))
        response = auth_service.authorize(jwt_request)
        if response is None:
            return jsonify({"error": "Invalid token"}), 401

        return jsonify(response.to_json()), 200

    @bp.route("/api/refresh/access", methods=["POST"])
    def refresh_access():
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400

        refT = data.get("refresh_token")
        if refT is None:
            return jsonify({"error": "'refresh_token' required"}), 400

        response = auth_service.refresh_accessToken(refT)
        if response == Error.e401:
            return jsonify({"error": "Invalid refresh token"}), 401
        return jsonify(response.to_json()), 200

    @bp.route("/api/refresh/refresh", methods=["POST"])
    def refresh_refresh():
        data = request.get_json(silent=True)
        if data is None:
            return jsonify({"error": "Request body must be JSON"}), 400

        refT = data.get("refresh_token")
        if refT is None:
            return jsonify({"error": "'refresh_token' required"}), 400

        response = auth_service.refresh_refreshToken(refT)
        if response == Error.e401:
            return jsonify({"error": "Invalid refresh token"}), 401
        return jsonify(response.to_json()), 200

    @bp.route("/api/user/<uuid:user_uuid>", methods=["GET"])
    def get_user(user_uuid: UUID):
        user = user_service.get_by_uuid(user_uuid)
        if user is None:
            return jsonify({"error": "User not found"}), 404
        if user_uuid != g.user_uuid:
            return jsonify({"error": "Access denied"}), 403
        return jsonify(WebUserMapper.to_web(user).to_json()), 200

    @bp.route("/api/user/", methods=["GET"])
    def get_user_by_accessToken():
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"error": "Authorization required"}), 401
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authorization required"}), 401

        acT = auth_header[len("Bearer "):]
        if not jwt_provider.validate_accessToken(acT):
            return jsonify({"error": "Invalid credentials"}), 401

        user_uuid = jwt_provider.get_uuid_from_token(acT)
        user = user_service.get_by_uuid(user_uuid)
        if user is None:
            return jsonify({"error": "User not found"}), 404
        return jsonify(WebUserMapper.to_web(user).to_json()), 200

    return bp