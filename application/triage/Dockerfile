FROM alpine:latest
RUN apk add python3 py3-pika
WORKDIR /app
COPY triage.py .
CMD ["python3", "-u", "triage.py"]