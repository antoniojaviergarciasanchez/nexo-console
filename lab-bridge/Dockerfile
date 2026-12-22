FROM python:3.12-slim
WORKDIR /app
COPY bridge.py /app/bridge.py
USER 65534:65534
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
CMD ["python", "bridge.py"]
