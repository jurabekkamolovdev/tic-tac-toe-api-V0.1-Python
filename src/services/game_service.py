from uuid import UUID
import datetime
from repositories.game_repository import GameRepository
from repositories.user_repository import UserRepository
from models.game import Game, GameStatus
from core.errors import GameException
from utils.game_logic import check_winner

class GameService:
    @staticmethod
    def create_game(current_user_id: UUID) -> Game:
        new_game = Game(
            player_x_id=current_user_id,
            status=GameStatus.WAITING_FOR_PLAYERS,
            current_turn_id=current_user_id
        )
        return GameRepository.create(new_game)

    @staticmethod
    def get_waiting_games():
        return GameRepository.get_waiting_games()

    @staticmethod
    def get_game_by_id(game_id: UUID) -> Game:
        game = GameRepository.get_by_id(game_id)
        if not game:
            raise GameException("O'yin topilmadi", 404)
        return game

    @staticmethod
    def join_game(game_id: UUID, current_user_id: UUID) -> Game:
        game = GameService.get_game_by_id(game_id)
        
        if game.status != GameStatus.WAITING_FOR_PLAYERS:
            raise GameException("O'yin band", 400)
            
        if game.player_x_id == current_user_id:
            raise GameException("O'z o'yiningizga qo'shila olmaysiz", 400)

        # 2chi o'yinchi - O belgisi egasi  
        game.player_o_id = current_user_id
        game.status = GameStatus.PLAYER_TURN
        return GameRepository.update(game)

    @staticmethod
    def make_move(game_id: UUID, current_user_id: UUID, position: int) -> Game:
        game = GameService.get_game_by_id(game_id)
        
        if game.status != GameStatus.PLAYER_TURN:
            raise GameException("O'yin tugagan yoki boshlanmagan", 400)
            
        if game.current_turn_id != current_user_id:
            raise GameException("Navbat sizniki emas!", 400)

        # Belgini aniqlash: X yoki O
        symbol = 'X' if game.player_x_id == current_user_id else 'O'
        idx = position - 1
        board_list = list(game.board)
        
        if board_list[idx] != '-':
            raise GameException("Katak band!", 400)
            
        board_list[idx] = symbol
        game.board = "".join(board_list)
        
        # G'olibni tekshirish
        winner = check_winner(game.board)
        
        if winner:
            game.finished_at = datetime.datetime.utcnow()
            
            # Statistika uchun userlarni olamiz
            player_x = UserRepository.get_by_id(game.player_x_id)
            player_o = UserRepository.get_by_id(game.player_o_id)
            
            if player_x: player_x.played_games += 1
            if player_o: player_o.played_games += 1
            
            if winner == 'DRAW':
                game.status = GameStatus.DRAW
            else:
                game.status = GameStatus.PLAYER_WIN
                if winner == 'X':
                    game.winner_id = game.player_x_id
                    if player_x: player_x.win_count += 1
                else:
                    game.winner_id = game.player_o_id
                    if player_o: player_o.win_count += 1
            
            game.current_turn_id = None
            if player_x: UserRepository.update(player_x)
            if player_o: UserRepository.update(player_o)
        else:
            # Navbatni boshqasiga o'tkazish
            game.current_turn_id = game.player_o_id if symbol == 'X' else game.player_x_id
            
        return GameRepository.update(game)

    @staticmethod
    def get_game_history(current_user_id: UUID):
        games = GameRepository.get_completed_games_by_user(current_user_id)
        return games

