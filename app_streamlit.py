import streamlit as st
import requests
import os

st.set_page_config(page_title="PDF Reader", layout="centered")

st.title("📄 Leitor de Propostas Comerciais")
st.markdown("---")

uploaded_file = st.file_uploader("Anexe seu PDF aqui:", type=['pdf'])

if uploaded_file is not None:
    st.info(f"✅ Arquivo selecionado: {uploaded_file.name}")
    
    if st.button("🔍 Processar PDF", use_container_width=True):
        with st.spinner("⏳ Processando... aguarde..."):
            try:
                files = {'pdf': uploaded_file.getvalue()}
                
                url = os.getenv('FLASK_URL', 'http://localhost:5000/processar-pdf')
                
                response = requests.post(url, files=files)
                
                if response.status_code == 200:
                    dados = response.json()
                    
                    st.success("✅ PDF processado com sucesso!")
                    
                    st.metric(
                        label="💰 Valor Total do Pedido",
                        value=dados['valor_total_pedido']
                    )
                    
                    st.markdown("---")
                    
                    st.subheader("📦 Modelos Extraídos")
                    
                    for i, item in enumerate(dados['itens'], 1):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.write(f"**Item {i}**")
                        with col2:
                            st.write(f"**Modelo:** {item['modelo']}")
                        with col3:
                            st.write(f"**Qtd:** {item['quantidade']} peças")
                        
                        st.markdown("---")
                    
                    st.info(f"✅ Total de {dados['total_de_itens']} modelos encontrados")
                    
                    import json
                    json_str = json.dumps(dados, ensure_ascii=False, indent=2)
                    st.download_button(
                        label="📥 Download Dados (JSON)",
                        data=json_str,
                        file_name="resultado.json",
                        mime="application/json"
                    )
                    
                else:
                    st.error(f"❌ Erro ao processar: {response.json()['erro']}")
                    
            except Exception as e:
                st.error(f"❌ Erro: {str(e)}")

else:
    st.info("👆 Clique acima para selecionar um PDF")
```

4. **Commit**

---

### **Passo 4: Cria `requirements.txt`**

1. **Add file** → **Create new file**
2. Nome: `requirements.txt`
3. Cola:
```
Flask==2.3.0
pdfplumber==0.10.3
Werkzeug==2.3.0
gunicorn==21.2.0
streamlit==1.28.0
requests==2.31.0
