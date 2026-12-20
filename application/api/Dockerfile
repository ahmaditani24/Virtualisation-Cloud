FROM python:3.12-alpine
RUN pip install flask flask-cors pika==1.3.2 pymongo
WORKDIR /app
COPY server.py .
EXPOSE 5000
CMD ["flask", "--app", "server.py", "run", "--host=0.0.0.0"]