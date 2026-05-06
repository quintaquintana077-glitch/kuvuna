"""
KUVUNA – Plataforma para pequenos agricultores angolanos
MVP v1  |  Flask + SQLite/PostgreSQL

Executar localmente:
  pip install -r requirements.txt
  python app.py

Testar o bot sem WhatsApp:
  GET /whatsapp/test?telefone=+244900000001&msg=1
"""

from flask import Flask, redirect, url_for, jsonify
from datetime import datetime
from config import Config
from models import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # ── Extensões ────────────────────────────────
    db.init_app(app)

    # ── Blueprints ───────────────────────────────
    from routes.whatsapp import whatsapp_bp
    from routes.admin    import admin_bp

    app.register_blueprint(whatsapp_bp, url_prefix='/whatsapp')
    app.register_blueprint(admin_bp,    url_prefix='/admin')

    # ── Rotas utilitárias ────────────────────────
    @app.route('/')
    def index():
        return {
            'app':     'KUVUNA MVP v1',
            'status':  'running',
            'docs': {
                'whatsapp_webhook': '/whatsapp/webhook (POST)',
                'bot_test':         '/whatsapp/test?telefone=+244x&msg=1',
                'admin':            '/admin/?token=kuvuna-admin-2024',
                'admin_api':        '/admin/api/metricas?token=kuvuna-admin-2024',
            }
        }

    @app.route('/health')
    def health():
        return jsonify({'status': 'ok', 'ts': datetime.utcnow().isoformat()})

    # ── Injectar 'now' nos templates ─────────────
    @app.context_processor
    def inject_now():
        return {'now': datetime.utcnow().strftime('%d/%m/%Y %H:%M')}

    # ── Criar tabelas (primeira execução / produção) ─
    with app.app_context():
        db.create_all()
        print("✅ Base de dados pronta.")

    return app


# ── Entry point ──────────────────────────────────
app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
