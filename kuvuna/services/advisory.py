"""
Módulo 2 – Aconselhamento Agrícola
Lógica baseada em regras fixas (sem IA no MVP).
"""

CULTURAS_VALIDAS = ['milho', 'soja', 'feijão', 'feijao']

# Tabela interna de conselhos por cultura
_CONSELHOS = {
    'milho': {
        'plantio':      'Outubro – Dezembro',
        'sementes':     '20–25 kg/ha',
        'espacamento':  '75 cm × 25 cm',
        'cuidados':     'Regar 2× por semana nas primeiras 4 semanas. Evitar encharcamento.',
    },
    'soja': {
        'plantio':      'Novembro – Janeiro',
        'sementes':     '60–80 kg/ha',
        'espacamento':  '45 cm × 5 cm',
        'cuidados':     'Solo bem drenado. Inocular sementes com rizóbio antes do plantio.',
    },
    'feijão': {
        'plantio':      'Setembro – Novembro',
        'sementes':     '80–100 kg/ha',
        'espacamento':  '50 cm × 20 cm',
        'cuidados':     'Atenção à lagarta e ao besouro. Colher quando as vagens estiverem secas.',
    },
}


def normalizar_cultura(cultura: str) -> str | None:
    """Normaliza input do utilizador para chave interna."""
    c = cultura.strip().lower()
    if c == 'feijao':
        c = 'feijão'
    if c in _CONSELHOS:
        return c
    return None


def obter_conselho(cultura: str) -> str:
    """Retorna mensagem formatada com conselhos para a cultura dada."""
    chave = normalizar_cultura(cultura)
    if not chave:
        return (
            "❌ Cultura não reconhecida.\n"
            "Culturas disponíveis: *milho*, *soja*, *feijão*."
        )

    c = _CONSELHOS[chave]
    return (
        f"🌱 *Conselhos para {chave.capitalize()}*\n\n"
        f"📅 *Época de Plantio:* {c['plantio']}\n"
        f"🌾 *Sementes:* {c['sementes']}\n"
        f"📏 *Espaçamento:* {c['espacamento']}\n"
        f"💡 *Cuidados:* {c['cuidados']}"
    )
