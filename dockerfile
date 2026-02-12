FROM python:3.9-slim

WORKDIR /app
COPY kagent.py .

RUN pip install kubernetes

CMD ["python", "-u", "kagent.py"]
