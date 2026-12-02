from uuid import UUID
from domain.model.game import Error
from web.model.signup_request import SignUpRequest
from web.model.jwt_models import JwtRequest, JwtResponse

class AuthService:

    def register(self, request: SignUpRequest) -> bool:
        raise NotImplementedError

    def authorize(self, request: JwtRequest) -> JwtResponse | None:
        raise NotImplementedError

    def refresh_accessToken(self, refT: str) -> JwtResponse | Error:
        raise NotImplementedError

    def refresh_refreshToken(self, refT: str) -> JwtResponse | Error:
        raise NotImplementedError