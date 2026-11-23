import re
import unicodedata
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # Permite que seu HTML/Live Server converse com o Python sem bloqueio

REGRAS = {
    r"\b(oi|ola|bom|boa|chat|dia)": "Olá! Sou o assistente do BateriaLimpa. Como posso ajudar?",
    r"\b(onde|ponto|loca|endere|olinda)": "Temos pontos de coleta em Olinda: Patteo (Casa Caiada), Ecoestação Peixinhos e Varadouro.",
    r"\b(cust|grat|pagar|quanto|caro)": "Não. O descarte nos pontos indicados é totalmente gratuito!",
    r"\b(dados|apagar|backup|salv)": "Basta somente fazer um backup dos dados e, posteriormente, restaurar o aparelho eletrônico para as configurações de fábrica antes de entregar.",
    r"\b(obrigad|vale|xa|tchau|tamo|junto)": "Por nada! Até mais!"
}

def remover_acentos(texto):
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    )

def responder(entrada):
    entrada = remover_acentos(entrada.lower())
    for padrao, resposta in REGRAS.items():
        if re.search(padrao, entrada):
            return resposta
    return "Pergunte sobre endereços de entrega, custos de descarte e dados do aparelho. Desculpe o meu entendimento!"

@app.route('/chat', methods=['POST'])
def chat():
    dados = request.get_json()
    mensagem_usuario = dados.get('mensagem', '')
    resposta_bot = responder(mensagem_usuario)
    return jsonify({'resposta': resposta_bot})

if __name__ == '__main__':
    app.run(debug=True)