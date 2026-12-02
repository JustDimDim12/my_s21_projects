from uuid import UUID
from flask_jwt_extended import create_access_token, create_refresh_token, decode_token
from jwt.exceptions import ExpiredSignatureError, InvalidTokenError, DecodeError

from domain.service.jwt_provider import JwtProvider
from domain.model.user import User

class JwtProviderImpl(JwtProvider):

    def accessToken_generation(self, user: User) -> str:
        access_token = create_access_token(identity=str(user.uuid))
        return access_token

    def refreshToken_generation(self, user: User) -> str:
        refresh_token = create_refresh_token(identity=str(user.uuid))
        return refresh_token

    def validate_accessToken(self, token: str) -> bool:
        try:
            payload = decode_token(token)
        except (ExpiredSignatureError, DecodeError, InvalidTokenError):
            return False
        if payload.get("type") == "access":
            return True
        else:
            return False

    def validate_refreshToken(self, token: str) -> bool:
        try:
            payload = decode_token(token)
        except (ExpiredSignatureError, DecodeError, InvalidTokenError):
            return False
        if payload.get("type") == "refresh":
            return True
        else:
            return False

    def get_uuid_from_token(self, token: str) -> UUID | None:
        try:
            payload = decode_token(token)
        except (ExpiredSignatureError, DecodeError, InvalidTokenError):
            return None
        res = payload["sub"]
        try:
            return UUID(res)
        except (ValueError, KeyError):
            return None