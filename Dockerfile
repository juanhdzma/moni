FROM node:26.15.1-slim AS build

WORKDIR /app/web

COPY web/package.json web/package-lock.json ./
RUN npm ci

COPY web/ ./
RUN npm run build


FROM python:3.15.3-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

RUN useradd --create-home --uid 1000 moni

COPY backend/requirements.txt backend/constraints.txt backend/
RUN pip install --no-cache-dir -c backend/constraints.txt -r backend/requirements.txt

COPY backend backend
COPY --from=build /app/web/dist /app/web/dist

# El volumen de datos se monta aquí; el usuario sin privilegios tiene que poder escribirlo.
RUN install -d -o moni -g moni /app/backend/data
USER moni

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=5s --start-period=15s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://127.0.0.1:80/api/auth/estado').read()"

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "80", "--no-proxy-headers", "--no-server-header", "--timeout-keep-alive", "30"]
