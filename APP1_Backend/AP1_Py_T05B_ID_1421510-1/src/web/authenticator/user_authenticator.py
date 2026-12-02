from flask import Flask, request, jsonify, g

from domain.service.auth_service import AuthService
from domain.service.jwt_provider import JwtProvider

PUBLIC_ENDPOINTS = frozenset({
    "auth.signup",
    "auth.login",
    "auth.refresh_access",
    "game.index",
    "game.game_page",
    "static",
})

class UserAuthenticator:
    def __init__(self, app: Flask, auth_service: AuthService, jwt_provider: JwtProvider) -> None:
        self._app = app
        self._auth_service = auth_service
        self._jwt_provider = jwt_provider
        app.before_request(self._check_auth)

    def _check_auth(self):
        if request.endpoint in PUBLIC_ENDPOINTS or request.endpoint is None:
            return None

        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({"error": "Authorization required"}), 401
        if not auth_header.startswith("Bearer "):
            return jsonify({"error": "Authorization required"}), 401

        access_token = auth_header[len("Bearer "):]
        if not self._jwt_provider.validate_accessToken(access_token):
            return jsonify({"error": "Invalid credentials"}), 401

        user_uuid = self._jwt_provider.get_uuid_from_token(access_token)
        if user_uuid is None:
            return jsonify({"error": "Invalid credentials"}), 401

        g.user_uuid = user_uuid
        return None