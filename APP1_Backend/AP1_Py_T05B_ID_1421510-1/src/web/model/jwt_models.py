from dataclasses import dataclass

@dataclass
class JwtRequest:
    login: str
    password: str

@dataclass
class JwtResponse:
    type: str
    access_token: str
    refresh_token: str

    def to_json(self) -> dict:
        return {
            "type": self.type,
            "access_token": self.access_token,
            "refresh_token": self.refresh_token
        }

@dataclass
class RefreshJwtRequest:
    refresh_token: str