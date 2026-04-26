FROM python:3.11-slim

WORKDIR /app

RUN pip install --no-cache-dir jinja2

COPY . .

VOLUME /app/storage

EXPOSE 3000

CMD ["python", "main.py"]
