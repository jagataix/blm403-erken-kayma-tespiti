# Etiketsiz Erken Kayma Uyarısı — İzleme Paneli (CPU)
# Derleme:   docker compose build        Çalıştırma: docker compose up   ->  http://localhost:8501
# Veri imaja konmaz; data/ ve results/ klasörleri salt okunur bağlanır (compose.yaml).
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONIOENCODING=utf-8 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false
WORKDIR /app

RUN pip install --no-cache-dir torch==2.6.0 torchvision==0.21.0 --index-url https://download.pytorch.org/whl/cpu
COPY requirements-panel.txt .
RUN pip install --no-cache-dir -r requirements-panel.txt

COPY src ./src
COPY demo ./demo
COPY panel ./panel
COPY scripts/deney_envanteri.py ./scripts/deney_envanteri.py

RUN useradd --create-home panel && chown -R panel /app
USER panel
EXPOSE 8501
HEALTHCHECK --interval=30s --timeout=5s --start-period=60s CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8501/_stcore/health')"
CMD ["streamlit", "run", "panel/app.py", "--server.address=0.0.0.0", "--server.port=8501", "--server.headless=true"]
