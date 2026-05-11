"""
KUVUNA – Plataforma para pequenos agricultores angolanos
MVP v1  |  Flask + SQLite/PostgreSQL
"""

from flask import Flask, render_template, jsonify
from datetime import datetime
from config import Config
from models import db


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)

    from routes.whatsapp import whatsapp_bp
    from routes.admin    import admin_bp
    from routes.public   import public_bp

    app.register_blueprint(whatsapp_bp, url_prefix='/whatsapp')
    app.register_blueprint(admin_bp,    url_prefix='/admin')
    app.register_blueprint(public_bp)

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/simulator')
    def simulator():
        return render_template('simulator.html')

    @app.route('/health')
    def health():
        return jsonify({'status': 'ok', 'ts': datetime.utcnow().isoformat()})

    @app.context_processor
    def inject_now():
        return {'now': datetime.utcnow().strftime('%d/%m/%Y %H:%M')}

    with app.app_context():
        db.create_all()
        print("✅ Base de dados pronta.")

    return app


app = create_app()

if __name__ == '__main__':
    app.run(debug=True, port=5000)
