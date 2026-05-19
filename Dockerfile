FROM python:3.11-slim

WORKDIR /app

COPY . .

RUN pip install --no-cache-dir \
    python-dotenv \
    imap-tools \
    langchain \
    langchain-core \
    langchain-community \
    langchain-groq

CMD ["python", "main.py"]