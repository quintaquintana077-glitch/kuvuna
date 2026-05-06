"""
Módulo Admin – Dashboard de métricas e gestão de utilizadores.
Rota base: /admin
"""

from flask import Blueprint, render_template, request, redirect, url_for, jsonify, abort
from functools import wraps
from datetime import datetime, timedelta
from models import db, User, FarmerData, Product, CreditLog, WhatsAppSession

admin_bp = Blueprint('admin', __name__)

ADMIN_TOKEN = 'kuvuna-admin-2024'   # trocar por variável de ambiente em produção


# ─── Autenticação simples por query param ───────────────────────
def require_admin(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.args.get('token') or request.headers.get('X-Admin-Token', '')
        if token != ADMIN_TOKEN:
            abort(403)
        return f(*args, **kwargs)
    return decorated


# ─── Métricas ───────────────────────────────────────────────────
def _metricas():
    sete_dias_atras = datetime.utcnow() - timedelta(days=7)

    total_users = User.query.filter_by(tipo='farmer').count()
    total_credit = CreditLog.query.count()
    total_products = Product.query.count()
    active_users = (
        WhatsAppSession.query
        .filter(WhatsAppSession.updated_at >= sete_dias_atras)
        .count()
    )
    # taxa de conclusão: usuarios com farmer_data / total users
    users_com_cadastro = FarmerData.query.count()
    taxa_conclusao = round((users_com_cadastro / total_users * 100), 1) if total_users > 0 else 0

    return {
        'total_users':      total_users,
        'total_credit':     total_credit,
        'total_products':   total_products,
        'active_users':     active_users,
        'taxa_conclusao':   taxa_conclusao,
        'users_com_cadastro': users_com_cadastro,
    }


# ─── Rotas ──────────────────────────────────────────────────────

@admin_bp.route('/')
@require_admin
def dashboard():
    metricas = _metricas()
    agricultores = (
        db.session.query(User, FarmerData)
        .outerjoin(FarmerData, User.id == FarmerData.user_id)
        .filter(User.tipo == 'farmer')
        .order_by(User.created_at.desc())
        .limit(20)
        .all()
    )
    produtos_recentes = (
        Product.query
        .order_by(Product.created_at.desc())
        .limit(10)
        .all()
    )
    return render_template(
        'admin/dashboard.html',
        metricas=metricas,
        agricultores=agricultores,
        produtos=produtos_recentes,
        token=request.args.get('token', ''),
    )


@admin_bp.route('/api/metricas')
@require_admin
def api_metricas():
    """JSON para integração externa ou polling."""
    return jsonify(_metricas())


@admin_bp.route('/api/agricultores')
@require_admin
def api_agricultores():
    rows = (
        db.session.query(User, FarmerData)
        .outerjoin(FarmerData, User.id == FarmerData.user_id)
        .filter(User.tipo == 'farmer')
        .order_by(User.created_at.desc())
        .all()
    )
    data = []
    for u, fd in rows:
        data.append({
            'id':        u.id,
            'nome':      u.nome,
            'telefone':  u.telefone,
            'farmer_id': fd.farmer_id if fd else None,
            'municipio': fd.municipio if fd else None,
            'cultura':   fd.cultura   if fd else None,
            'area':      fd.area      if fd else None,
            'created_at': u.created_at.isoformat(),
        })
    return jsonify(data)


@admin_bp.route('/api/produtos')
@require_admin
def api_produtos():
    rows = (
        Product.query
        .order_by(Product.created_at.desc())
        .limit(50)
        .all()
    )
    data = [{
        'id':         p.id,
        'produto':    p.produto,
        'quantidade': p.quantidade,
        'preco':      p.preco,
        'vendedor':   p.user.nome      if p.user else None,
        'telefone':   p.user.telefone  if p.user else None,
        'created_at': p.created_at.isoformat(),
    } for p in rows]
    return jsonify(data)


@admin_bp.route('/api/validar_utilizador/<int:user_id>', methods=['POST'])
@require_admin
def validar_utilizador(user_id):
    """Activa / desactiva agricultor (moderação simples)."""
    user = User.query.get_or_404(user_id)
    acao = request.json.get('acao', '')   # 'aprovar' | 'remover'
    if acao == 'remover':
        db.session.delete(user)
        db.session.commit()
        return jsonify({'status': 'removido', 'id': user_id})
    return jsonify({'status': 'ok', 'nome': user.nome})
