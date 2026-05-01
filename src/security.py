from flask_jwt_extended import create_access_token, create_refresh_token, decode_token
from src.models import User

class JwtProvider:
    @staticmethod
    def generate_access_token(user: User) -> str:
        return create_access_token(identity=str(user.id))

    @staticmethod
    def generate_refresh_token(user: User) -> str:
        return create_refresh_token(identity=str(user.id))

    @staticmethod
    def validate_access_token(token: str) -> bool:
        try:
            decoded = decode_token(token)
            if decoded['type'] != 'access':
                return False
            return True
        except Exception:
            return False

    @staticmethod
    def validate_refresh_token(token: str) -> bool:
        try:
            decoded = decode_token(token)
            if decoded['type'] != 'refresh':
                return False
            return True
        except Exception:
            return False

    @staticmethod
    def extract_uuid_from_token(token: str) -> str:
        try:
            decoded = decode_token(token)
            return decoded['sub']
        except Exception:
            return None
