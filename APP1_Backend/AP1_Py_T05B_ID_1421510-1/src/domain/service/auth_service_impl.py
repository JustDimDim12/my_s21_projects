from domain.service.auth_service import AuthService
from domain.service.jwt_provider import JwtProvider
from domain.service.user_service import UserService
from web.model.jwt_models import JwtRequest, JwtResponse
from web.model.signup_request import SignUpRequest
from domain.model.game import Error

class AuthServiceImpl(AuthService):

    def __init__(self, service: UserService, provider: JwtProvider) -> None:
        self._user_service = service
        self._jwt_provider = provider

    def register(self, request: SignUpRequest) -> bool:
        user = self._user_service.register(request.login, request.password)
        return user is not None

    def authorize(self, request: JwtRequest) -> JwtResponse | None:
        if not request:
            return None

        uuid = self._user_service.authenticate(request.login, request.password)
        if uuid is None:
            return None

        user = self._user_service.get_by_uuid(uuid)
        if user is None:
            return None

        acT = self._jwt_provider.accessToken_generation(user)
        refT = self._jwt_provider.refreshToken_generation(user)
        return JwtResponse(type="Bearer", access_token=acT, refresh_token=refT)

    def refresh_accessToken(self, refT: str) -> JwtResponse | Error:
        if self._jwt_provider.validate_refreshToken(refT) == False:
            return Error.e401

        uuid = self._jwt_provider.get_uuid_from_token(refT)
        if uuid is None:
            return Error.e401

        user = self._user_service.get_by_uuid(uuid)
        if user is None:
            return Error.e401

        acT = self._jwt_provider.accessToken_generation(user)
        return JwtResponse(type="Bearer", access_token=acT, refresh_token=refT)

    def refresh_refreshToken(self, refT: str) -> JwtResponse | Error:
        if self._jwt_provider.validate_refreshToken(refT) == False:
            return Error.e401

        uuid = self._jwt_provider.get_uuid_from_token(refT)
        if uuid is None:
            return Error.e401

        user = self._user_service.get_by_uuid(uuid)
        if user is None:
            return Error.e401

        acT = self._jwt_provider.accessToken_generation(user)
        refT = self._jwt_provider.refreshToken_generation(user)
        return JwtResponse(type="Bearer", access_token=acT, refresh_token=refT)