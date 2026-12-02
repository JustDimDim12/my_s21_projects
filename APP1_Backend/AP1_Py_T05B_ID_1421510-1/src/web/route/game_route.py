from flask import Flask
from domain.service.game_service import GameService
from domain.service.user_service import UserService
from domain.service.jwt_provider import JwtProvider
from datasource.repository.game_repository import GameRepository
from web.module.game_module import create_game_blueprint


def register_routes(app: Flask, service: GameService, user_service: UserService, jwt_provider: JwtProvider, repository: GameRepository) -> None:
    app.register_blueprint(create_game_blueprint(service, user_service, jwt_provider, repository))