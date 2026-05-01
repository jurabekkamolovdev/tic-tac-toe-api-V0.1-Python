import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from src.models import db, User, Game, JwtResponse
from src.security import JwtProvider
from sqlalchemy import or_

def check_winner(board):
    win_conf = [
        (0, 1, 2), (3, 4, 5), (6, 7, 8),
        (0, 3, 6), (1, 4, 7), (2, 5, 8),
        (0, 4, 8), (2, 4, 6)
    ]
    for a, b, c in win_conf:
        if board[a] == board[b] == board[c] and board[a] != '-':
            return board[a]
    if '-' not in board:
        return 'DRAW'
    return None

class UserService:
    @staticmethod
    def register(login, password):
        if User.query.filter_by(login=login).first():
            return None # Already exists
        new_user = User(login=login, password=generate_password_hash(password))
        db.session.add(new_user)
        db.session.commit()
        return new_user

    @staticmethod
    def login(login, password):
        user = User.query.filter_by(login=login).first()
        if user and check_password_hash(user.password, password):
            access_token = JwtProvider.generate_access_token(user)
            refresh_token = JwtProvider.generate_refresh_token(user)
            return JwtResponse(
                type="Bearer",
                accessToken=access_token,
                refreshToken=refresh_token
            )
        return None

    @staticmethod
    def get_by_id(user_id):
        return User.query.filter_by(id=user_id).first()

class GameService:
    @staticmethod
    def create_game(user_id):
        new_game = Game(
            player_x_id=user_id,
            status="WAITING",
            current_turn=user_id
        )
        db.session.add(new_game)
        db.session.commit()
        return new_game

    @staticmethod
    def get_waiting_games():
        return Game.query.filter_by(status='WAITING').all()

    @staticmethod
    def join_game(game_id, user_id):
        game = Game.query.filter_by(id=game_id).first()
        if not game or game.status != "WAITING":
            return None, "Game not available"
        if game.player_x_id == user_id:
            return None, "Cannot join own game"
        
        game.player_o_id = user_id
        game.status = "IN_PROGRESS"
        db.session.commit()
        return game, "Success"

    @staticmethod
    def make_move(game_id, user_id, position):
        game = Game.query.filter_by(id=game_id).first()
        if not game: return None, "Game not found"
        if game.status != 'IN_PROGRESS': return None, "Game not in progress"
        if game.current_turn != user_id: return None, "Not your turn"
        
        if not (1 <= position <= 9): return None, "Invalid position"
        
        idx = position - 1
        board_list = list(game.board)
        if board_list[idx] != '-': return None, "Position taken"
        
        symbol = 'X' if game.player_x_id == user_id else 'O'
        board_list[idx] = symbol
        game.board = "".join(board_list)
        
        winner = check_winner(game.board)
        if winner:
            game.status = 'FINISHED' if winner != 'DRAW' else 'DRAW'
            if winner != 'DRAW':
                game.winner_id = game.player_x_id if winner == 'X' else game.player_o_id
        else:
            game.current_turn = game.player_o_id if symbol == 'X' else game.player_x_id
            
        db.session.commit()
        return game, "Success"

    @staticmethod
    def get_game_details(game_id):
        return Game.query.filter_by(id=game_id).first()

    @staticmethod
    def get_completed_games(user_id):
        return Game.query.filter(
            ((Game.player_x_id == user_id) | (Game.player_o_id == user_id)) & 
            ((Game.status == 'FINISHED') | (Game.status == 'DRAW'))
        ).order_by(Game.created_at.desc()).all()

    @staticmethod
    def get_leaderboard(limit=10):
        users = User.query.all()
        leaderboard = []
        for user in users:
            wins = Game.query.filter_by(winner_id=user.id).count()
            total_games = Game.query.filter(
                ((Game.player_x_id == user.id) | (Game.player_o_id == user.id)) & 
                ((Game.status == 'FINISHED') | (Game.status == 'DRAW'))
            ).count()
            
            ratio = round(wins / total_games, 2) if total_games > 0 else 0.0
            
            leaderboard.append({
                "login": user.login,
                "wins": wins,
                "total_games": total_games,
                "ratio": ratio
            })
            
        leaderboard.sort(key=lambda x: x['ratio'], reverse=True)
        return leaderboard[:limit]
