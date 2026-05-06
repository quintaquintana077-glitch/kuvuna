import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'kuvuna-mvp-secret-2024')
    # SQLite por default (MVP). Para PostgreSQL: DATABASE_URL=postgresql://user:pass@host/db
    # Render fornece URLs com prefixo "postgres://" — SQLAlchemy exige "postgresql://"
    _db_url = os.environ.get('DATABASE_URL', 'sqlite:///kuvuna.db')
    SQLALCHEMY_DATABASE_URI = _db_url.replace('postgres://', 'postgresql://', 1)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # Twilio (WhatsApp)
    TWILIO_ACCOUNT_SID  = os.environ.get('TWILIO_ACCOUNT_SID', '')
    TWILIO_AUTH_TOKEN   = os.environ.get('TWILIO_AUTH_TOKEN', '')
    TWILIO_FROM_NUMBER  = os.environ.get('TWILIO_FROM_NUMBER', 'whatsapp:+14155238886')

    # Sessão WhatsApp: timeout em minutos
    SESSION_TIMEOUT_MINUTES = 2
