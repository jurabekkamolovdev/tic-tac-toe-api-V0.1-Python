import uuid
import datetime
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.dialects.postgresql import UUID
from dataclasses import dataclass

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    login = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Game(db.Model):
    __tablename__ = 'games'
    id = db.Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    board = db.Column(db.String(9), default="-" * 9)
    status = db.Column(db.String(20), default="WAITING") 
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    
    player_x_id = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=True)
    player_o_id = db.Column(UUID(as_uuid=True), db.ForeignKey('users.id'), nullable=True)
    
    current_turn = db.Column(UUID(as_uuid=True), nullable=True)
    winner_id = db.Column(UUID(as_uuid=True), nullable=True)

@dataclass
class JwtRequest:
    login: str
    password: str

@dataclass
class JwtResponse:
    type: str
    accessToken: str
    refreshToken: str

@dataclass
class RefreshJwtRequest:
    refreshToken: str
