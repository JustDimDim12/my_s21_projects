from uuid import UUID

from domain.model.user import User

class JwtProvider:

    def accessToken_generation(self, user: User) -> str:
        raise NotImplementedError

    def refreshToken_generation(self, user: User) -> str:
        raise NotImplementedError

    def validate_accessToken(self, token: str) -> bool:
        raise NotImplementedError

    def validate_refreshToken(self, token: str) -> bool:
        raise NotImplementedError

    def get_uuid_from_token(self, token: str) -> UUID | None:
        raise NotImplementedError