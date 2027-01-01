FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY evaluation/ ./evaluation/
COPY .env.example ./.env.example

RUN useradd --create-home appuser && chown -R appuser:appuser /app
USER appuser

EXPOSE 8000

CMD ["python", "-m", "app.interface.web_demo", "--provider", "mock", "--host", "0.0.0.0", "--port", "8000", "--allow-external", "--demo-pin", "2027"]
