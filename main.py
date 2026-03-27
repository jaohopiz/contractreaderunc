from flask import Flask, request, jsonify
import pdfplumber
import re
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

@app.route('/processar-pdf', methods=['POST'])
def processar_pdf():
    if 'pdf' not in request.files:
        return jsonify({'erro': 'Nenhum arquivo PDF foi enviado'}), 400
    
    arquivo = request.files['pdf']
    
    if arquivo.filename == '':
        return jsonify({'erro': 'Arquivo sem nome'}), 400
    
    try:
        filename = secure_filename(arquivo.filename)
        caminho_temp = f"/tmp/{filename}"
        arquivo.save(caminho_temp)
        
        with pdfplumber.open(caminho_temp) as pdf:
            texto_completo = ""
            for page in pdf.pages:
                texto_completo += page.extract_text()
        
        match_valor = re.search(r'Valor total do pedido:\s*R\$\s*([\d.,]+)', texto_completo)
        valor_total_pedido = match_valor.group(1) if match_valor else "Não encontrado"
        
        modelos = re.findall(r'MODELO:\s*(.+?)\s+Obs', texto_completo)
        quantidades = re.findall(r'Total de Peças\s*(\d+)', texto_completo)
        
        dados_extraidos = []
        for i, modelo in enumerate(modelos):
            quantidade = quantidades[i] if i < len(quantidades) else "Não encontrado"
            dados_extraidos.append({
                'modelo': modelo.strip(),
                'quantidade': str(quantidade),
                'valor_total_pedido': valor_total_pedido
            })
        
        os.remove(caminho_temp)
        
        print("\n" + "="*80)
        print("✅ DADOS EXTRAÍDOS DO PDF")
        print("="*80)
        
        for i, item in enumerate(dados_extraidos, 1):
            print(f"\n📦 ITEM {i}:")
            print(f"   Modelo: {item['modelo']}")
            print(f"   Quantidade: {item['quantidade']} peças")
        
        print(f"\n💰 VALOR TOTAL DO PEDIDO: R$ {valor_total_pedido}")
        print("="*80 + "\n")
        
        return jsonify({
            'sucesso': True,
            'itens': dados_extraidos,
            'valor_total_pedido': valor_total_pedido,
            'total_de_itens': len(dados_extraidos)
        }), 200
        
    except Exception as e:
        print(f"❌ ERRO: {str(e)}")
        return jsonify({'erro': f'Erro ao processar PDF: {str(e)}'}), 500

@app.route('/teste', methods=['GET'])
def teste():
    return jsonify({
        'mensagem': '✅ Servidor rodando!',
        'endpoint': '/processar-pdf (POST)'
    }), 200

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)
