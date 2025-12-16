import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'clave-secreta-desarrollo')
    
    # Render usa DATABASE_URL con postgres://, pero SQLAlchemy necesita postgresql://
    database_url = os.getenv('DATABASE_URL', 'sqlite:///pos_system.db')
    if database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    
    SQLALCHEMY_DATABASE_URI = database_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    LICENSE_KEY = os.getenv('LICENSE_KEY', '')
