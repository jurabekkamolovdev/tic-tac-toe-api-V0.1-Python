import jwt
import datetime
from core.config import Config
from uuid import UUID
from core.errors import GameException

class JwtProvider:
    @staticmethod
    def create_access_token(user_id: UUID) -> str:
        payload = {
            'sub': str(user_id),
            'type': 'access',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=Config.JWT_ACCESS_TOKEN_EXPIRES)
        }
        return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')

    @staticmethod
    def create_refresh_token(user_id: UUID) -> str:
        payload = {
            'sub': str(user_id),
            'type': 'refresh',
            'exp': datetime.datetime.utcnow() + datetime.timedelta(seconds=Config.JWT_REFRESH_TOKEN_EXPIRES)
        }
        return jwt.encode(payload, Config.JWT_SECRET_KEY, algorithm='HS256')

    @staticmethod
    def decode_token(token: str, token_type: str = 'access') -> dict:
        try:
            payload = jwt.decode(token, Config.JWT_SECRET_KEY, algorithms=['HS256'])
            if payload.get('type') != token_type:
                raise GameException(f"Noto'g'ri token turi. Kutilgan: {token_type}", 401)
            return payload
        except jwt.ExpiredSignatureError:
            raise GameException("Token eskirgan", 401)
        except jwt.InvalidTokenError:
            raise GameException("Yaroqsiz token", 401)
