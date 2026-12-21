FROM python:3.12-slim

WORKDIR /flaskblog

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .
COPY AI ./AI
COPY config ./config
COPY exceptions ./exceptions
COPY forms ./forms
COPY helpers ./helpers
COPY models ./models
COPY repositories ./repositories
COPY routes ./routes
COPY static ./static
COPY templates ./templates

EXPOSE 8000

CMD ["python", "app.py"]