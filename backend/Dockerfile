FROM python:3.13-slim@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir --only-binary=:all: -r requirements.txt && pip check \
    && install -d -o 10001 -g 10001 -m 700 /data
COPY api.py solve.py backend/
COPY recognition/*.py backend/recognition/
COPY solver/*.py backend/solver/
COPY data/words.tsv data/manifest.json data/Copyright backend/data/
COPY HEIC-NOTICE.md /usr/share/doc/qless/
ADD --chmod=644 --checksum=sha256:75f530b7154bc93e7ecf846edfc0416bf5f490612de8c45983c36385aa742b42 https://github.com/strukturag/libheif/releases/download/v1.21.2/libheif-1.21.2.tar.gz /usr/src/heic/
ADD --chmod=644 --checksum=sha256:b92beb6b53c346db9a8fae968d686ab706240099cdd5aff87777362d668b0de7 https://github.com/strukturag/libde265/releases/download/v1.0.16/libde265-1.0.16.tar.gz /usr/src/heic/
ADD --chmod=644 --checksum=sha256:58151840d0d60507330654a466b06cbf7ca8fb3759eadb5234d70b4dc2bc990c https://files.pythonhosted.org/packages/34/4a/4a18057a7b64254abdcc4f78d92503fc4f5b8fcc66da118ba87989111ee8/pi_heif-1.3.0.tar.gz /usr/src/heic/
RUN chmod 755 /usr/src/heic && python -c "import pi_heif; i=pi_heif.libheif_info(); assert i['libheif']=='1.21.2' and '1.0.16' in i['decoders']['libde265'] and 'x265' not in i['encoders']"
ENV PYTHONDONTWRITEBYTECODE=1 QLESS_LEDGER=/data/recognition.sqlite3
USER 10001:10001
RUN test -r /usr/src/heic/libheif-1.21.2.tar.gz && python -c "from backend.solver.lexicon import load; load()"
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s CMD ["python","-c","import urllib.request; urllib.request.urlopen('http://127.0.0.1:8000/api/health',timeout=3).close()"]
CMD ["python","-m","uvicorn","backend.api:app","--host","0.0.0.0","--port","8000","--workers","1","--no-access-log","--proxy-headers"]
