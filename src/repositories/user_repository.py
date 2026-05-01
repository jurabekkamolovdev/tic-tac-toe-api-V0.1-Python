from models.user import User
from core.database import db

class UserRepository:
    @staticmethod
    def get_by_login(login: str) -> User:
        return User.query.filter_by(login=login).first()

    @staticmethod
    def get_by_id(user_id) -> User:
        return User.query.filter_by(id=user_id).first()

    @staticmethod
    def create(user: User) -> User:
        db.session.add(user)
        db.session.commit()
        return user
        
    @staticmethod
    def update(user: User) -> User:
        db.session.commit()
        return user

    @staticmethod
    def get_top_players(limit: int = 10):
        # Eng ko'p yutganlar ro'yxati (eng oddiy win ratio - win count orqali)
        return User.query.order_by(User.win_count.desc()).limit(limit).all()
