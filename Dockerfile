# 阶段一：构建 H5 静态资源（在 Linux 容器中安装依赖，避免复制 Windows 下的 node_modules）
FROM node:20-alpine AS builder

WORKDIR /app

COPY package.json ./
# Windows 生成的 package-lock.json 仅含 win32 原生可选依赖，容器内重新解析以获得 Linux 的 rollup/esbuild 二进制
RUN npm install --no-audit --no-fund

# 本项目采用 HBuilderX 根目录结构（manifest.json 在根目录而非 src/），需显式指定输入目录
ENV UNI_INPUT_DIR=/app
COPY . .
RUN npm run build:h5

# 阶段二：运行后端 API（SQLite 持久化）+ 托管前端静态页面，非 root 运行
FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    DATA_DIR=/app/data \
    STATIC_DIR=/app/static \
    PORT=8080

COPY server/app.py /app/app.py
COPY --from=builder /app/dist/build/h5 /app/static
# Windows 上下文复制的文件可能丢失其他用户的读权限，显式修正后再切换到非 root 用户
RUN chmod 0644 /app/app.py \
    && chmod -R a+rX /app/static \
    && mkdir -p /app/data \
    && chown -R 10001:10001 /app/data \
    && chmod 700 /app/data

USER 10001:10001
EXPOSE 8080
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.environ.get('PORT','8080')+'/api/health',timeout=2)"

CMD ["python", "/app/app.py"]
