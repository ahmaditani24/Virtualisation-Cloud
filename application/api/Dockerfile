FROM alpine:latest
RUN apk add py3-flask py3-flask-cors py3-pika
WORKDIR /app
COPY server.py .
EXPOSE 5000
CMD ["flask", "--app", "server.py", "run", "--host=0.0.0.0"]