FROM python:3.11-slim

WORKDIR /app

COPY . .

WORKDIR /app/data/demo-graph-data/code

RUN pip install --no-cache-dir -r requirements.txt

CMD ["python", "-u", "sync_to_neo4j.py"]
