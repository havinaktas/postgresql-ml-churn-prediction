FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./src ./src
COPY ./data ./data

CMD ["sh", "-c", "python src/seed.py && python src/main.py"]