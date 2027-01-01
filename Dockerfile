# Stage 1: Build Next.js static frontend (same-origin API paths)
FROM node:22-alpine AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
# Leave NEXT_PUBLIC_API_URL empty so the client uses same-origin /api/v1
ENV NEXT_PUBLIC_API_URL=""
RUN npm run build

# Stage 2: FastAPI backend serving both API (/api/*) and frontend (/)
FROM python:3.12-slim
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=frontend-builder /app/frontend/out ./static

ENV APP_ENV=production
EXPOSE 8000
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
