#!/bin/bash

set -e
cd /app
python - <<'PY'
import json
import os
from pathlib import Path

settings = {name: os.getenv(name, "") for name in ("VITE_AMAP_WEB_JS_KEY", "VITE_AMAP_SECURITY_JS_CODE")}
Path("frontend/dist/assets/runtime-config.js").write_text(
    "window.tripstarConfig = " + json.dumps(settings) + ";", encoding="utf-8"
)
PY

# 获取服务端口和地址，默认为 0.0.0.0:7860
BIND_HOST=${HOST:-0.0.0.0}
BIND_PORT=${PORT:-7860}

echo "🚀 启动旅途星辰 AI 旅行助手..."
echo "   绑定的地址: ${BIND_HOST}:${BIND_PORT}"
echo "   工作目录: $(pwd)"

exec gunicorn backend.app.api.main:app \
  --bind ${BIND_HOST}:${BIND_PORT} \
  --workers 1 \
  --worker-class uvicorn.workers.UvicornWorker \
  --timeout "${GUNICORN_TIMEOUT:-900}" \
  --access-logfile - \
  --error-logfile -
