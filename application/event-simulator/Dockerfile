FROM python:3.12-alpine
RUN pip install requests
WORKDIR /app
COPY simulator.py .
CMD ["python3", "-u", "simulator.py"]