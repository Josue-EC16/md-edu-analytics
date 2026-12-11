FROM python:3.10.6-slim
WORKDIR /srv/edu
COPY requirements.txt requirements-lock.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --system --uid 10001 --no-create-home eduanalytics
COPY --chown=eduanalytics:eduanalytics . ./
USER eduanalytics
ENV EDU_PORT=8000 PYTHONDONTWRITEBYTECODE=1
EXPOSE 8000
HEALTHCHECK CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ['EDU_PORT']+'/api/v1/health/ready',timeout=3)"
CMD ["sh", "-c", "exec python -m uvicorn app.main:app --host 0.0.0.0 --port \"$EDU_PORT\""]
