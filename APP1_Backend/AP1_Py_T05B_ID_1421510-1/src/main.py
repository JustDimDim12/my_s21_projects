import os
from datetime import timedelta
from flask import Flask
from flask_jwt_extended import JWTManager

from di.container import Container
from datasource.database import init_db
from web.authenticator.user_authenticator import UserAuthenticator
from web.route.game_route import register_routes
from web.route.auth_route import register_auth_routes


def create_app() -> Flask:
    app = Flask(
        __name__,
        template_folder="web/templates",
        static_folder="web/static"
    )
    app.config["JWT_SECRET_KEY"] = os.environ.get("JWT_SECRET_KEY", "dev-secret-change-me")
    app.config["JWT_ACCESS_TOKEN_EXPIRES"] = timedelta(minutes=30)
    app.config["JWT_REFRESH_TOKEN_EXPIRES"] = timedelta(days=7)
    jwt = JWTManager(app)


    init_db()
    container = Container()
    register_routes(app, container.game_service, container.user_service, container.jwt_provider, container.game_repository)
    register_auth_routes(app, container.auth_service, container.user_service, container.jwt_provider)
    UserAuthenticator(app, container.auth_service, container.jwt_provider)
    return app


if __name__ == "__main__":
    create_app().run()