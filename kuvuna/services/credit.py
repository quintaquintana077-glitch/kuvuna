"""
Módulo 3 – Simulação de Crédito (CRÍTICO)
Fórmula obrigatória conforme especificação técnica.

score  = (area * 10) + peso_cultura
credito = score * 1000  [Kz]

Pesos:  milho=20  |  soja=25  |  feijão=15
"""

PESO_CULTURA = {
    'milho':  20,
    'soja':   25,
    'feijão': 15,
    'feijao': 15,
}

LIMITE_MAXIMO_KZ = 5_000_000   # teto de segurança no MVP


def calcular_credito(area: float, cultura: str) -> dict:
    """
    Retorna dicionário com score e valor estimado em Kz.
    Raises ValueError se os inputs forem inválidos.
    """
    if area <= 0:
        raise ValueError("Área deve ser maior que zero.")

    chave = cultura.strip().lower()
    if chave not in PESO_CULTURA:
        raise ValueError(f"Cultura '{cultura}' não suportada. Use: milho, soja ou feijão.")

    peso   = PESO_CULTURA[chave]
    score  = (area * 10) + peso
    credito = min(score * 1000, LIMITE_MAXIMO_KZ)

    return {
        'area':    area,
        'cultura': chave if chave != 'feijao' else 'feijão',
        'peso':    peso,
        'score':   score,
        'credito': credito,
    }


def formatar_mensagem(resultado: dict) -> str:
    """Formata a mensagem de saída para o agricultor."""
    c = resultado
    credito_fmt = f"{c['credito']:,.0f}".replace(',', '.')
    return (
        f"💰 *Simulação de Crédito KUVUNA*\n\n"
        f"🌱 Cultura: {c['cultura'].capitalize()}\n"
        f"📐 Área: {c['area']} ha\n"
        f"📊 Score: {c['score']:.0f}\n\n"
        f"✅ *Você pode ter acesso a até:*\n"
        f"*{credito_fmt} Kz* para produção\n\n"
        f"⚠️ _Esta é uma simulação. Não é crédito real ainda._"
    )
