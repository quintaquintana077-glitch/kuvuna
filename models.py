from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    id        = db.Column(db.Integer, primary_key=True)
    nome      = db.Column(db.String(100), nullable=False)
    telefone  = db.Column(db.String(30), unique=True, nullable=False)
    tipo      = db.Column(db.String(20), default='farmer')   # farmer | buyer | admin
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    farmer_data  = db.relationship('FarmerData',  backref='user', uselist=False, cascade='all, delete-orphan')
    products     = db.relationship('Product',     backref='user', cascade='all, delete-orphan')
    credit_logs  = db.relationship('CreditLog',   backref='user', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<User {self.nome} ({self.telefone})>'


class FarmerData(db.Model):
    __tablename__ = 'farmer_data'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    farmer_id  = db.Column(db.String(20), unique=True)   # #FARMER_00123
    municipio  = db.Column(db.String(100))
    cultura    = db.Column(db.String(50))                # milho | soja | feijão
    area       = db.Column(db.Float)                     # hectares

    def __repr__(self):
        return f'<FarmerData {self.farmer_id}>'


class Product(db.Model):
    __tablename__ = 'products'

    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    produto    = db.Column(db.String(50), nullable=False)
    quantidade = db.Column(db.Float, nullable=False)     # kg
    preco      = db.Column(db.Float, nullable=False)     # Kz/kg
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Product {self.produto} {self.quantidade}kg>'


class CreditLog(db.Model):
    __tablename__ = 'credit_logs'

    id        = db.Column(db.Integer, primary_key=True)
    user_id   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    score     = db.Column(db.Float)
    valor     = db.Column(db.Float)                      # Kz
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)


class WhatsAppSession(db.Model):
    """Guarda o estado da conversa WhatsApp por número de telefone."""
    __tablename__ = 'whatsapp_sessions'

    id         = db.Column(db.Integer, primary_key=True)
    telefone   = db.Column(db.String(30), unique=True, nullable=False)
    estado     = db.Column(db.String(50), default='menu')
    dados_temp = db.Column(db.Text, default='{}')        # JSON temporário do fluxo
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    def get_dados(self):
        return json.loads(self.dados_temp or '{}')

    def set_dados(self, d: dict):
        self.dados_temp = json.dumps(d, ensure_ascii=False)

    def reset(self):
        self.estado     = 'menu'
        self.dados_temp = '{}'
        self.updated_at = datetime.utcnow()
