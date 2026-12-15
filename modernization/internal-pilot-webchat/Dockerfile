FROM node:22-bookworm-slim AS frontend
WORKDIR /build
COPY frontend/ ./
RUN npm install -g pnpm@10.6.0 && pnpm install --frozen-lockfile && pnpm build
FROM python:3.13-slim-bookworm
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
COPY --from=frontend /api/static/react ./static
USER 10001
EXPOSE 8080
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "1", "--threads", "8", "--timeout", "240", "--access-logfile", "/dev/null", "app:app"]
