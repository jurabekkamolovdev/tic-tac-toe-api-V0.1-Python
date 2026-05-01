import uuid
from flask import Blueprint, request, jsonify, g
from src.services import UserService, GameService
from src.security import JwtProvider
from src.models import JwtRequest, RefreshJwtRequest
from functools import wraps

api = Blueprint('api', __name__)

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            return jsonify({'message': 'Authorization header is missing'}), 401
        
        try:
            token = auth_header.split(" ")[1]
        except IndexError:
            return jsonify({'message': 'Token format is invalid'}), 401

        if not JwtProvider.validate_access_token(token):
            return jsonify({'message': 'Token is invalid or expired'}), 401
            
        user_id_str = JwtProvider.extract_uuid_from_token(token)
        try:
           g.user_id = uuid.UUID(user_id_str)
        except (ValueError, TypeError):
           return jsonify({'message': 'Invalid token subject'}), 401

        return f(*args, **kwargs)
    return decorated

@api.route('/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('login') or not data.get('password'):
        return jsonify({'error': 'Missing login or password'}), 400
    
    user = UserService.register(data['login'], data['password'])
    if not user:
        return jsonify({'error': 'User already exists'}), 409
    return jsonify({'success': True, 'message': 'User created'}), 201

@api.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('login') or not data.get('password'):
        return jsonify({'error': 'Missing data'}), 400
    
    response = UserService.login(data['login'], data['password'])
    if response:
        return jsonify({
            'accessToken': response.accessToken,
            'refreshToken': response.refreshToken,
            'type': response.type
        }), 200
    return jsonify({'error': 'Invalid credentials'}), 401

@api.route('/refresh', methods=['POST'])
def refresh():
    data = request.get_json()
    if not data or not data.get('accessToken'): # REQUIREMENT: receive refreshToken? 
    # README says: "Add a method to refresh the accessToken that accepts a refreshToken"
    # But usually endpoint receives it in body.
    # Checks: "For accessToken refresh... Allow unauthenticated access"
        pass

    # Actually let's look at the body.
    refresh_token = data.get('refreshToken')
    if not refresh_token:
        return jsonify({'error': 'Missing refreshToken'}), 400
        
    if not JwtProvider.validate_refresh_token(refresh_token):
         return jsonify({'error': 'Invalid refresh token'}), 401
         
    user_id = JwtProvider.extract_uuid_from_token(refresh_token)
    user = UserService.get_by_id(user_id)
    if not user:
        return jsonify({'error': 'User not found'}), 404
        
    new_access_token = JwtProvider.generate_access_token(user)
    return jsonify({'accessToken': new_access_token}), 200

# Endpoint for refreshing REFRESH token (as per README requirements)
@api.route('/refresh_refresh', methods=['POST'])
def refresh_refresh_token():
    data = request.get_json()
    refresh_token = data.get('refreshToken')
    if not refresh_token: return jsonify({'error': 'Missing refreshToken'}), 400
    
    if not JwtProvider.validate_refresh_token(refresh_token):
         return jsonify({'error': 'Invalid refresh token'}), 401
         
    user_id = JwtProvider.extract_uuid_from_token(refresh_token)
    user = UserService.get_by_id(user_id)
    
    new_refresh_token = JwtProvider.generate_refresh_token(user)
    return jsonify({'refreshToken': new_refresh_token}), 200


@api.route('/games', methods=['POST'])
@token_required
def create_game():
    game = GameService.create_game(g.user_id)
    return jsonify({'message': 'New game created', 'game_id': game.id}), 201

@api.route('/games', methods=['GET'])
def get_games():
    games = GameService.get_waiting_games()
    output = [{'id': g.id, 'player_x': g.player_x_id} for g in games]
    return jsonify({'games': output}), 200

@api.route('/games/<uuid:game_id>/join', methods=['POST'])
@token_required
def join_game(game_id):
    game, msg = GameService.join_game(game_id, g.user_id)
    if not game:
        return jsonify({'message': msg}), 400
    return jsonify({'message': 'Joined game', 'status': game.status}), 200

@api.route('/games/<uuid:game_id>/move', methods=['POST'])
@token_required
def make_move(game_id):
    data = request.get_json()
    position = data.get('position')
    
    game, msg = GameService.make_move(game_id, g.user_id, position)
    if not game:
        return jsonify({'message': msg}), 400 # Or 404 depending on msg
        
    return jsonify({'board': game.board, 'status': game.status, 'winner': game.winner_id}), 200

@api.route('/games/<uuid:game_id>', methods=['GET'])
@token_required
def get_game_details(game_id):
    game = GameService.get_game_details(game_id)
    if not game: return jsonify({'message': 'Game not found'}), 404
    return jsonify({
        'id': game.id, 'board': game.board, 'status': game.status,
        'player_x': game.player_x_id, 'player_o': game.player_o_id,
        'winner': game.winner_id, 'current_turn': game.current_turn
    }), 200

@api.route('/games/history', methods=['GET'])
@token_required
def game_history():
    games = GameService.get_completed_games(g.user_id)
    output = []
    for game in games:
        result = "YUTQAZDI"
        if game.status == 'DRAW': result = "DURRANG"
        elif str(game.winner_id) == str(g.user_id): result = "G'ALABA"
        
        output.append({
            'id': game.id,
            'created_at': game.created_at,
            'status': game.status,
            'result': result,
            'board': game.board
        })
    return jsonify({'history': output}), 200

@api.route('/leaderboard', methods=['GET'])
@token_required
def get_leaderboard():
    limit = request.args.get('top', 10, type=int)
    leaderboard = GameService.get_leaderboard(limit)
    return jsonify(leaderboard), 200

@api.route('/users/me', methods=['GET'])
@token_required
def get_me():
    user = UserService.get_by_id(g.user_id)
    if not user: return jsonify({'message': 'User not found'}), 404
    return jsonify({'id': user.id, 'login': user.login}), 200
