FROM python:3.11-slim

WORKDIR /app

# Install build dependencies for psutil
RUN apt-get update && \
    apt-get install -y gcc python3-dev && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && \
    apt-get purge -y gcc python3-dev && \
    apt-get autoremove -y

COPY app.py .

EXPOSE 8080

CMD ["python", "app.py"]

