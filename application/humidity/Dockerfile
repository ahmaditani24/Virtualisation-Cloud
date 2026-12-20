FROM python:3.12-alpine
RUN pip install pika==1.3.2 pymongo
WORKDIR /app
COPY humidity.py .
CMD ["python3", "-u", "humidity.py"]