"""
Rotas públicas – Marketplace e API de produtos sem autenticação.
"""
from flask import Blueprint, render_template, jsonify, request
from models import db, Product, User, FarmerData

public_bp = Blueprint('public', __name__)


@public_bp.route('/marketplace')
def marketplace():
    return render_template('marketplace.html')


@public_bp.route('/api/produtos-publicos')
def api_produtos_publicos():
    """Retorna produtos disponíveis no mercado (sem auth)."""
    cultura = request.args.get('cultura', '').lower()
    ordem   = request.args.get('ordem', 'recente')   # recente | preco_asc | preco_desc

    q = Product.query

    if cultura and cultura != 'todos':
        q = q.filter(Product.produto == cultura)

    if ordem == 'preco_asc':
        q = q.order_by(Product.preco.asc())
    elif ordem == 'preco_desc':
        q = q.order_by(Product.preco.desc())
    else:
        q = q.order_by(Product.created_at.desc())

    produtos = q.limit(50).all()

    data = []
    for p in produtos:
        fd = p.user.farmer_data if p.user else None
        data.append({
            'id':         p.id,
            'produto':    p.produto,
            'quantidade': p.quantidade,
            'preco':      p.preco,
            'vendedor':   p.user.nome     if p.user else 'Anónimo',
            'telefone':   p.user.telefone if p.user else '',
            'municipio':  fd.municipio    if fd else '—',
            'created_at': p.created_at.strftime('%d/%m/%Y %H:%M'),
        })
    return jsonify(data)


@public_bp.route('/api/stats-publicas')
def api_stats_publicas():
    """Estatísticas públicas para o marketplace."""
    total_produtos  = Product.query.count()
    total_farmers   = User.query.filter_by(tipo='farmer').count()
    culturas = db.session.query(
        Product.produto, db.func.count(Product.id)
    ).group_by(Product.produto).all()
    return jsonify({
        'total_produtos': total_produtos,
        'total_farmers':  total_farmers,
        'por_cultura':    {c: n for c, n in culturas},
    })
