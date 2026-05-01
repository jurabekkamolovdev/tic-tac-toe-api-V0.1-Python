import bcrypt
from functools import wraps
from flask import request, jsonify
from models.user import User
from core.jwt_provider import JwtProvider

def hash_password(password: str) -> str:
    """Parolni bcrypt yordamida heshlash"""
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password(hashed_password: str, plain_password: str) -> bool:
    """Kiritilgan parolni heshlangan parol bilan solishtirish"""
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def auth_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'message': 'Avtorizatsiya talab qilinadi!'}), 401
        
        try:
            # Kutish formati: "Bearer <token>"
            parts = auth_header.split(" ")
            if len(parts) != 2 or parts[0] != "Bearer":
                return jsonify({'message': "Noto'g'ri token formati!"}), 401
                
            token = parts[1]
            payload = JwtProvider.decode_token(token, token_type='access')
            import uuid
            user_id = uuid.UUID(payload.get('sub'))
            
            user = User.query.filter_by(id=user_id).first()
            if not user:
                return jsonify({'message': "Foydalanuvchi topilmadi!"}), 401
                
        except Exception as e:
            # GameException yoki boshqa xatolar
            return jsonify({'message': str(e)}), 401

        return f(current_user=user, *args, **kwargs)
    return decorated
