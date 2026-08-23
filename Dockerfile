FROM python:3.14-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN python scripts/rebuild_index.py
EXPOSE 8000 8501
CMD ["uvicorn","app.api.server:app","--host","0.0.0.0","--port","8000"]
