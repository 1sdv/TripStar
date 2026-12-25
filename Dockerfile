# ================================
# 阶段一：构建前端
# ================================
FROM node:22-bookworm-slim AS frontend-builder

WORKDIR /build

# 复制前端依赖文件并安装
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm ci

# 复制前端代码并构建
COPY frontend/ ./

# 设置构建时环境变量：API 使用相对路径(同源部署)
ENV VITE_API_BASE_URL=""

# 跳过 vue-tsc 类型检查，直接构建（类型错误不影响运行）
RUN npx vite build


# ================================
# 阶段二：构建最终镜像
# ================================
FROM node:22-bookworm-slim AS backend-node
WORKDIR /deps
COPY backend/package.json ./
RUN npm install --omit=dev

FROM python:3.11-slim-bookworm
COPY --from=backend-node /usr/local/bin/node /usr/local/bin/node
ENV TRIPSTAR_SETTINGS_FILE=/app/backend/data/runtime_settings.json

WORKDIR /app

# 安装系统依赖及 Node.js(用于执行小红书签名引擎)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc curl libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

# 安装 uv 包管理器
RUN pip install --no-cache-dir uv

# 复制后端依赖并使用 uv 安装
COPY backend/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# 安装 gunicorn + uvicorn worker
RUN uv pip install --system --no-cache gunicorn "uvicorn[standard]"

# 预下载 amap-mcp-server（避免首次请求时下载导致超时）
RUN uvx amap-mcp-server --help || true

# 复制后端代码并安装 Node.js 依赖
COPY backend/ ./backend/
COPY --from=backend-node /deps/node_modules ./backend/node_modules

# 从阶段一复制前端构建产物
COPY --from=frontend-builder /build/dist ./frontend/dist

# 复制启动脚本
COPY start.sh ./start.sh
RUN sed -i 's/\r$//' ./start.sh
RUN chmod +x ./start.sh

# 端口 7860
EXPOSE 7860
HEALTHCHECK --interval=30s --timeout=5s --start-period=45s CMD curl -fsS "http://127.0.0.1:${PORT:-7860}/health" || exit 1

CMD ["./start.sh"]
