import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    # Ma'lumotlar bazasi URL. 
    # Foydalanuvchi tizimida global 'DATABASE_URL' (masalan ishlamayotgan Postgres) 
    # tizimni buzmasligi uchun maxsus 'TICTACTOE_DB_URL' dan qidiramiz yoki to'g'ridan to'g'ri SQLite ishlatamiz.
    db_path = BASE_DIR / "instance" / "tictactoe.db"
    
    # Keling, doimiy barqaror ishlashi uchun to'g'ridan-to'g'ri SQLite o'rnatamiz 
    # (Global configdagi xatolar aralashmasligi uchun)
    SQLALCHEMY_DATABASE_URI = os.getenv('TICTACTOE_DB_URL', f'sqlite:///{db_path}')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # JWT & Avtorizatsiya sozlamalari
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'xavfsiz_jwt_kalit_123_tictactoe')
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 1 soat
    JWT_REFRESH_TOKEN_EXPIRES = 86400  # 24 soat (1 kun)
