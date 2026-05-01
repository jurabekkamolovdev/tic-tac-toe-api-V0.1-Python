from flask import Blueprint, jsonify
from repositories.user_repository import UserRepository

users_bp = Blueprint('users', __name__, url_prefix='/users')

@users_bp.route('/<uuid:user_id>', methods=['GET'])
def get_user_info(user_id):
    user = UserRepository.get_by_id(user_id)
    if not user:
        return jsonify({'message': 'User topilmadi'}), 404
    return jsonify({'id': str(user.id), 'login': user.login}), 200

@users_bp.route('/leaderboard', methods=['GET'])
def get_leaderboard():
    top_players = UserRepository.get_top_players(limit=10)
    output = []
    
    for player in top_players:
        win_ratio = 0
        if player.played_games > 0:
            win_ratio = (player.win_count / player.played_games) * 100
            
        output.append({
            'username': player.login,
            'played_games': player.played_games,
            'wins': player.win_count,
            'win_ratio': round(win_ratio, 2)
        })
        
    return jsonify({'leaderboard': output}), 200
