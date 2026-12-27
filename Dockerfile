# 阶段一：构建 H5 静态资源（在 Linux 容器中安装依赖，避免复制 Windows 下的 node_modules）
FROM node:20-alpine AS builder

WORKDIR /app

COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build:h5

# 阶段二：运行后端 API（SQLite 持久化）+ 托管前端静态页面，单容器单端口
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    DATA_DIR=/app/data \
    STATIC_DIR=/app/static \
    PORT=80

COPY server/app.py /app/app.py
COPY --from=builder /app/dist/build/h5 /app/static
RUN mkdir -p /app/data

VOLUME ["/app/data"]
EXPOSE 80
CMD ["python", "/app/app.py"]
