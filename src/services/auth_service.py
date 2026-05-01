from repositories.user_repository import UserRepository
from models.user import User
from core.security import hash_password, check_password
from core.jwt_provider import JwtProvider

class AuthService:
    @staticmethod
    def register(data: dict):
        login = data.get('login')
        password = data.get('password')

        existing_user = UserRepository.get_by_login(login)
        if existing_user:
            return {"error": "Bunday login band!"}, 409

        hashed_password = hash_password(password)
        new_user = User(login=login, password=hashed_password)
        UserRepository.create(new_user)
        
        return {"success": True, "message": "Foydalanuvchi yaratildi", "id": new_user.id}, 201

    @staticmethod
    def login(data: dict):
        login = data.get('login')
        password = data.get('password')

        user = UserRepository.get_by_login(login)
        if user and check_password(user.password, password):
            access_token = JwtProvider.create_access_token(user.id)
            refresh_token = JwtProvider.create_refresh_token(user.id)
            return {"access_token": access_token, "refresh_token": refresh_token}, 200
        
        return {"error": "Login yoki parol xato!"}, 401
        
    @staticmethod
    def refresh_token(data: dict):
        refresh_token = data.get('refresh_token')
        payload = JwtProvider.decode_token(refresh_token, token_type='refresh')
        import uuid
        user_id_str = payload.get('sub')
        user_id = uuid.UUID(user_id_str) if user_id_str else None
        
        user = UserRepository.get_by_id(user_id)
        if not user:
             return {"error": "Foydalanuvchi topilmadi!"}, 401
             
        new_access_token = JwtProvider.create_access_token(user.id)
        return {"access_token": new_access_token}, 200
