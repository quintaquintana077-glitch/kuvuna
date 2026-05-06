"""
Rota do webhook WhatsApp (Twilio / Meta Cloud API).
POST /whatsapp/webhook
"""

from flask import Blueprint, request, Response
from services.bot import processar_mensagem

whatsapp_bp = Blueprint('whatsapp', __name__)


@whatsapp_bp.route('/webhook', methods=['POST'])
def webhook():
    """
    Twilio envia form-data com campos 'From' e 'Body'.
    Meta Cloud API envia JSON – adaptar conforme fornecedor.
    """
    # ── Twilio ──────────────────────────────
    telefone = request.form.get('From', '').replace('whatsapp:', '')
    mensagem = request.form.get('Body', '').strip()

    # ── Meta Cloud API (descomentar se necessário) ──
    # import json
    # payload  = request.get_json(silent=True) or {}
    # entry    = payload.get('entry', [{}])[0]
    # changes  = entry.get('changes', [{}])[0]
    # value    = changes.get('value', {})
    # msgs     = value.get('messages', [])
    # if not msgs:
    #     return Response('OK', status=200)
    # telefone = msgs[0].get('from', '')
    # mensagem = msgs[0].get('text', {}).get('body', '').strip()

    if not telefone or not mensagem:
        return Response('Bad Request', status=400)

    resposta = processar_mensagem(telefone, mensagem)

    # Twilio espera TwiML
    twiml = (
        '<?xml version="1.0" encoding="UTF-8"?>'
        '<Response>'
        f'<Message>{resposta}</Message>'
        '</Response>'
    )
    return Response(twiml, mimetype='text/xml', status=200)


@whatsapp_bp.route('/test', methods=['GET', 'POST'])
def test():
    """Endpoint de teste local (sem Twilio)."""
    telefone = request.args.get('telefone', '+244900000001')
    mensagem = request.args.get('msg', 'menu')
    resposta = processar_mensagem(telefone, mensagem)
    return {'resposta': resposta, 'telefone': telefone, 'mensagem': mensagem}
