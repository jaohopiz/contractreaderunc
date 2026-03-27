FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY main.py app_streamlit.py ./

EXPOSE 8501 8080

CMD bash -c "streamlit run app_streamlit.py --server.port=8501 --server.address=0.0.0.0 & gunicorn --bind :8080 --workers 1 --timeout 0 main:app"
