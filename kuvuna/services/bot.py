"""
Máquina de estados do bot WhatsApp KUVUNA.

Estados:
  menu               → Menu principal
  cadastro_nome      → A aguardar nome completo
  cadastro_municipio → A aguardar município
  cadastro_cultura   → A aguardar cultura
  cadastro_area      → A aguardar área (ha)
  conselho_cultura   → A aguardar cultura para aconselhamento
  credito_area       → A aguardar área para crédito
  credito_cultura    → A aguardar cultura para crédito
  market_produto     → A aguardar nome do produto
  market_quantidade  → A aguardar quantidade (kg)
  market_preco       → A aguardar preço (Kz/kg)
"""

from datetime import datetime, timedelta
from models import db, User, FarmerData, Product, CreditLog, WhatsAppSession
from services.advisory import obter_conselho, normalizar_cultura
from services.credit import calcular_credito, formatar_mensagem
from config import Config

MUNICIPIOS = [
    'Humpata', 'Lubango', 'Matala', 'Chiange', 'Cacula',
    'Caconda', 'Caluquembe', 'Quipungo', 'Chicomba',
    'Jamba', 'Gambos', 'Bibala', 'Namibe', 'Tômbwa',
]

PRODUTOS_VALIDOS = ['milho', 'soja', 'feijão', 'feijao', 'mandioca', 'batata-doce', 'amendoim']

CULTURAS_VALIDAS = ['milho', 'soja', 'feijão', 'feijao']

MENU_PRINCIPAL = (
    "🌿 *Bem-vindo à KUVUNA!*\n\n"
    "Escolha uma opção:\n"
    "1️⃣ - Cadastro\n"
    "2️⃣ - Aconselhamento Agrícola\n"
    "3️⃣ - Simular Crédito\n"
    "4️⃣ - Vender Produto\n"
    "5️⃣ - Ver Mercado\n\n"
    "_Envie o número da opção desejada._"
)


# ─────────────────────────────────────────────
# Helpers de sessão
# ─────────────────────────────────────────────

def _get_or_create_session(telefone: str) -> WhatsAppSession:
    session = WhatsAppSession.query.filter_by(telefone=telefone).first()
    if not session:
        session = WhatsAppSession(telefone=telefone)
        db.session.add(session)
        db.session.commit()
    return session


def _check_timeout(session: WhatsAppSession) -> bool:
    """Retorna True se a sessão expirou (> SESSION_TIMEOUT_MINUTES)."""
    timeout = timedelta(minutes=Config.SESSION_TIMEOUT_MINUTES)
    return datetime.utcnow() - session.updated_at > timeout


def _save_session(session: WhatsAppSession, estado: str, dados: dict = None):
    session.estado     = estado
    session.updated_at = datetime.utcnow()
    if dados is not None:
        session.set_dados(dados)
    db.session.commit()


def _gerar_farmer_id() -> str:
    count = FarmerData.query.count() + 1
    return f"FARMER_{count:05d}"


# ─────────────────────────────────────────────
# Motor principal
# ─────────────────────────────────────────────

def processar_mensagem(telefone: str, mensagem: str) -> str:
    """
    Recebe telefone e texto, retorna a resposta do bot.
    Esta função é chamada pelo webhook do WhatsApp.
    """
    texto = mensagem.strip()
    session = _get_or_create_session(telefone)

    # Timeout → reset para menu
    if _check_timeout(session) and session.estado != 'menu':
        session.reset()
        db.session.commit()
        return "⏱️ Sessão expirada. " + MENU_PRINCIPAL

    # Comando universal: "menu" ou "0" → volta ao menu
    if texto.lower() in ('menu', '0', 'voltar', 'inicio', 'início'):
        _save_session(session, 'menu', {})
        return MENU_PRINCIPAL

    estado = session.estado

    # ── MENU PRINCIPAL ──────────────────────
    if estado == 'menu':
        return _handle_menu(telefone, session, texto)

    # ── CADASTRO ────────────────────────────
    elif estado == 'cadastro_nome':
        return _cadastro_nome(session, texto)

    elif estado == 'cadastro_municipio':
        return _cadastro_municipio(session, texto)

    elif estado == 'cadastro_cultura':
        return _cadastro_cultura(session, texto)

    elif estado == 'cadastro_area':
        return _cadastro_area(telefone, session, texto)

    # ── ACONSELHAMENTO ──────────────────────
    elif estado == 'conselho_cultura':
        return _conselho_cultura(session, texto)

    # ── CRÉDITO ─────────────────────────────
    elif estado == 'credito_cultura':
        return _credito_cultura(session, texto)

    elif estado == 'credito_area':
        return _credito_area(telefone, session, texto)

    # ── MARKETPLACE ─────────────────────────
    elif estado == 'market_produto':
        return _market_produto(session, texto)

    elif estado == 'market_quantidade':
        return _market_quantidade(session, texto)

    elif estado == 'market_preco':
        return _market_preco(telefone, session, texto)

    else:
        session.reset()
        db.session.commit()
        return MENU_PRINCIPAL


# ─────────────────────────────────────────────
# Handlers por estado
# ─────────────────────────────────────────────

def _handle_menu(telefone, session, texto):
    if texto == '1':
        # Verifica se já está cadastrado
        user = User.query.filter_by(telefone=telefone).first()
        if user and user.farmer_data:
            fd = user.farmer_data
            return (
                f"✅ *Já estás cadastrado!*\n\n"
                f"👤 Nome: {user.nome}\n"
                f"🏘️ Município: {fd.municipio}\n"
                f"🌱 Cultura: {fd.cultura}\n"
                f"📐 Área: {fd.area} ha\n"
                f"🪪 ID: #{fd.farmer_id}\n\n"
                f"Envie *menu* para voltar."
            )
        _save_session(session, 'cadastro_nome', {})
        return "📝 *Cadastro KUVUNA*\n\nQual é o seu *nome completo*?"

    elif texto == '2':
        _save_session(session, 'conselho_cultura', {})
        return (
            "🌱 *Aconselhamento Agrícola*\n\n"
            "Qual é a sua cultura principal?\n"
            "• milho\n• soja\n• feijão"
        )

    elif texto == '3':
        user = User.query.filter_by(telefone=telefone).first()
        if user and user.farmer_data:
            fd = user.farmer_data
            _save_session(session, 'credito_area',
                          {'cultura': fd.cultura, 'area_pre': fd.area})
            return (
                f"💰 *Simulação de Crédito*\n\n"
                f"Cultura registada: *{fd.cultura}*\n"
                f"Área registada: *{fd.area} ha*\n\n"
                f"Qual é a área cultivada (hectares)?\n"
                f"_(Prima Enter para usar {fd.area} ha)_\n"
                f"_(Ou escreva um novo valor)_"
            )
        _save_session(session, 'credito_cultura', {})
        return (
            "💰 *Simulação de Crédito*\n\n"
            "Qual é a sua cultura principal?\n"
            "• milho\n• soja\n• feijão"
        )

    elif texto == '4':
        user = User.query.filter_by(telefone=telefone).first()
        if not user:
            return "⚠️ Precisas de fazer o *Cadastro* primeiro.\nEnvie *1* para cadastrar."
        _save_session(session, 'market_produto', {})
        return (
            "🛒 *Vender Produto*\n\n"
            "Qual produto quer vender?\n"
            "• milho\n• soja\n• feijão\n• mandioca\n• batata-doce\n• amendoim"
        )

    elif texto == '5':
        return _ver_mercado()

    else:
        return (
            "❓ Opção inválida. Envie o *número* da opção:\n\n"
            + MENU_PRINCIPAL
        )


# ── CADASTRO ─────────────────────────────────

def _cadastro_nome(session, texto):
    if len(texto) < 3:
        return "❌ Nome inválido. Por favor, escreva o seu *nome completo*."
    dados = session.get_dados()
    dados['nome'] = texto
    mun_lista = '\n'.join(f"• {m}" for m in MUNICIPIOS)
    _save_session(session, 'cadastro_municipio', dados)
    return (
        f"✅ Nome: *{texto}*\n\n"
        f"🏘️ Qual é o seu *município*?\n\n{mun_lista}"
    )


def _cadastro_municipio(session, texto):
    municipio = texto.strip().title()
    # Aceita qualquer valor (o MVP não restringe estritamente)
    if len(municipio) < 2:
        return "❌ Município inválido. Tente novamente."
    dados = session.get_dados()
    dados['municipio'] = municipio
    _save_session(session, 'cadastro_cultura', dados)
    return (
        f"✅ Município: *{municipio}*\n\n"
        f"🌱 Qual é a sua *cultura principal*?\n"
        f"• milho\n• soja\n• feijão"
    )


def _cadastro_cultura(session, texto):
    cultura = texto.strip().lower()
    if cultura == 'feijao':
        cultura = 'feijão'
    if cultura not in ['milho', 'soja', 'feijão']:
        return "❌ Cultura inválida. Escolha: *milho*, *soja* ou *feijão*."
    dados = session.get_dados()
    dados['cultura'] = cultura
    _save_session(session, 'cadastro_area', dados)
    return (
        f"✅ Cultura: *{cultura}*\n\n"
        f"📐 Qual é o tamanho da sua área cultivada? (em hectares)\n"
        f"_Exemplo: 2 ou 3.5_"
    )


def _cadastro_area(telefone, session, texto):
    try:
        area = float(texto.replace(',', '.'))
        if area <= 0:
            raise ValueError
    except ValueError:
        return "❌ Área inválida. Escreva um número. _Exemplo: 2 ou 3.5_"

    dados = session.get_dados()
    dados['area'] = area

    # Verifica se utilizador já existe (re-cadastro)
    user = User.query.filter_by(telefone=telefone).first()
    if not user:
        user = User(nome=dados['nome'], telefone=telefone, tipo='farmer')
        db.session.add(user)
        db.session.flush()

    if user.farmer_data:
        fd = user.farmer_data
        fd.municipio = dados['municipio']
        fd.cultura   = dados['cultura']
        fd.area      = area
    else:
        farmer_id = _gerar_farmer_id()
        fd = FarmerData(
            user_id   = user.id,
            farmer_id = farmer_id,
            municipio = dados['municipio'],
            cultura   = dados['cultura'],
            area      = area,
        )
        db.session.add(fd)

    db.session.commit()

    _save_session(session, 'menu', {})
    return (
        f"🎉 *Cadastro concluído!*\n\n"
        f"👤 Nome: {user.nome}\n"
        f"🏘️ Município: {fd.municipio}\n"
        f"🌱 Cultura: {fd.cultura}\n"
        f"📐 Área: {fd.area} ha\n"
        f"🪪 ID: *#{fd.farmer_id}*\n\n"
        f"Bem-vindo à KUVUNA! 🌿\n\n"
        f"Envie *menu* para ver outras opções."
    )


# ── ACONSELHAMENTO ───────────────────────────

def _conselho_cultura(session, texto):
    resposta = obter_conselho(texto)
    _save_session(session, 'menu', {})
    return resposta + "\n\n_Envie *menu* para voltar._"


# ── CRÉDITO ──────────────────────────────────

def _credito_cultura(session, texto):
    cultura = texto.strip().lower()
    if cultura == 'feijao':
        cultura = 'feijão'
    if cultura not in ['milho', 'soja', 'feijão']:
        return "❌ Cultura inválida. Escolha: *milho*, *soja* ou *feijão*."
    dados = session.get_dados()
    dados['cultura'] = cultura
    _save_session(session, 'credito_area', dados)
    return "📐 Qual é a área cultivada (em hectares)?\n_Exemplo: 3 ou 5.5_"


def _credito_area(telefone, session, texto):
    dados = session.get_dados()

    # Se enter/vazio e havia área pré-preenchida
    if texto == '' and 'area_pre' in dados:
        area = dados['area_pre']
    else:
        try:
            area = float(texto.replace(',', '.'))
            if area <= 0:
                raise ValueError
        except ValueError:
            return "❌ Área inválida. Escreva um número. _Exemplo: 3 ou 5.5_"

    cultura = dados.get('cultura', 'milho')

    try:
        resultado = calcular_credito(area, cultura)
    except ValueError as e:
        _save_session(session, 'menu', {})
        return f"❌ Erro: {e}\n\nEnvie *menu* para voltar."

    # Guarda log
    user = User.query.filter_by(telefone=telefone).first()
    if user:
        log = CreditLog(user_id=user.id, score=resultado['score'], valor=resultado['credito'])
        db.session.add(log)
        db.session.commit()

    _save_session(session, 'menu', {})
    return formatar_mensagem(resultado) + "\n\n_Envie *menu* para voltar._"


# ── MARKETPLACE ──────────────────────────────

def _market_produto(session, texto):
    produto = texto.strip().lower()
    if produto == 'feijao':
        produto = 'feijão'
    if produto not in PRODUTOS_VALIDOS:
        lista = '\n'.join(f"• {p}" for p in PRODUTOS_VALIDOS)
        return f"❌ Produto inválido. Escolha:\n{lista}"
    dados = session.get_dados()
    dados['produto'] = produto
    _save_session(session, 'market_quantidade', dados)
    return f"✅ Produto: *{produto}*\n\n📦 Qual é a quantidade disponível? (em kg)\n_Exemplo: 500_"


def _market_quantidade(session, texto):
    try:
        qty = float(texto.replace(',', '.'))
        if qty <= 0:
            raise ValueError
    except ValueError:
        return "❌ Quantidade inválida. Escreva um número maior que zero."
    dados = session.get_dados()
    dados['quantidade'] = qty
    _save_session(session, 'market_preco', dados)
    return f"✅ Quantidade: *{qty} kg*\n\n💵 Qual é o preço por kg? (em Kz)\n_Exemplo: 250_"


def _market_preco(telefone, session, texto):
    try:
        preco = float(texto.replace(',', '.'))
        if preco <= 0:
            raise ValueError
    except ValueError:
        return "❌ Preço inválido. Escreva um número maior que zero."

    dados = session.get_dados()
    user = User.query.filter_by(telefone=telefone).first()
    if not user:
        _save_session(session, 'menu', {})
        return "❌ Utilizador não encontrado. Faça o cadastro primeiro (opção 1)."

    produto = Product(
        user_id    = user.id,
        produto    = dados['produto'],
        quantidade = dados['quantidade'],
        preco      = preco,
    )
    db.session.add(produto)
    db.session.commit()

    _save_session(session, 'menu', {})
    return (
        f"✅ *Produto publicado com sucesso!*\n\n"
        f"🛒 {dados['produto'].capitalize()} – {dados['quantidade']} kg – {preco:.0f} Kz/kg\n"
        f"📞 Contacto: {telefone}\n\n"
        f"Compradores podem contactá-lo pelo WhatsApp.\n"
        f"_Envie *menu* para voltar._"
    )


# ── VER MERCADO ──────────────────────────────

def _ver_mercado() -> str:
    produtos = (
        Product.query
        .order_by(Product.created_at.desc())
        .limit(10)
        .all()
    )
    if not produtos:
        return (
            "📭 *Mercado KUVUNA*\n\n"
            "Ainda não há produtos disponíveis.\n"
            "Seja o primeiro a publicar! (Opção 4)\n\n"
            "_Envie *menu* para voltar._"
        )

    linhas = ["🛒 *Mercado KUVUNA*\n"]
    for p in produtos:
        contacto = p.user.telefone if p.user else 'N/D'
        linhas.append(
            f"• {p.produto.capitalize()} – {p.quantidade:.0f} kg – {p.preco:.0f} Kz/kg\n"
            f"  📞 {contacto}"
        )
    linhas.append("\n_Envie *menu* para voltar._")
    return '\n'.join(linhas)
