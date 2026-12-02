from domain.service.game_service import GameService
from domain.service.game_service_impl import GameServiceImpl
from domain.service.jwt_provider import JwtProvider
from domain.service.jwt_provider_impl import JwtProviderImpl
from domain.service.user_service import UserService
from domain.service.user_service_impl import UserServiceImpl
from domain.service.auth_service import AuthService
from domain.service.auth_service_impl import AuthServiceImpl
from datasource.repository.game_repository import GameRepository, WinPercentRepository
from datasource.repository.user_repository import UserRepository
from datasource.repository.game_repository_impl import GameRepositoryImpl, WinPercentRepositoryImpl
from datasource.repository.user_repository_impl import UserRepositoryImpl


class Container:
    def __init__(self) -> None:
        self._game_repository = GameRepositoryImpl()
        self._user_repository = UserRepositoryImpl()
        self._wp_repository = WinPercentRepositoryImpl()
        self._jwt_provider = JwtProviderImpl()
        self._game_service = GameServiceImpl(self._game_repository, self._wp_repository)
        self._user_service = UserServiceImpl(self._user_repository)
        self._auth_service = AuthServiceImpl(self._user_service, self._jwt_provider)

    @property
    def game_repository(self) -> GameRepository:
        return self._game_repository

    @property
    def game_service(self) -> GameService:
        return self._game_service

    @property
    def user_repository(self) -> UserRepository:
        return self._user_repository

    @property
    def user_service(self) -> UserService:
        return self._user_service

    @property
    def wp_repository(self) -> WinPercentRepository:
        return self._wp_repository

    @property
    def auth_service(self) -> AuthService:
        return self._auth_service

    @property
    def jwt_provider(self) -> JwtProvider:
        return self._jwt_provider