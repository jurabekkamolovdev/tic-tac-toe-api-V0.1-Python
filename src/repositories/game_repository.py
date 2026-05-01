from uuid import UUID
from models.game import Game, GameStatus
from core.database import db

class GameRepository:
    @staticmethod
    def create(game: Game) -> Game:
        db.session.add(game)
        db.session.commit()
        return game
        
    @staticmethod
    def update(game: Game) -> Game:
        db.session.commit()
        return game

    @staticmethod
    def get_by_id(game_id: UUID) -> Game:
        return Game.query.filter_by(id=game_id).first()

    @staticmethod
    def get_waiting_games():
        return Game.query.filter_by(status=GameStatus.WAITING_FOR_PLAYERS).all()

    @staticmethod
    def get_completed_games_by_user(user_id: UUID):
        return Game.query.filter(
            ((Game.player_x_id == user_id) | (Game.player_o_id == user_id)),
            (Game.status.in_([GameStatus.PLAYER_WIN, GameStatus.DRAW]))
        ).order_by(Game.finished_at.desc()).all()
