FROM python:3.11.14-slim
RUN pip install --no-cache-dir --only-binary=:all: Pillow==12.2.0 pillow-heif==1.3.0
WORKDIR /check
COPY check.py .
ENTRYPOINT ["python", "check.py"]
