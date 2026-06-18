#!/bin/bash
# =============================================================
# 启动服务脚本
# =============================================================

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "启动美妆智能简报平台..."

# 启动后端
echo "[1/2] 启动后端服务 (FastAPI + APScheduler)..."
cd "$PROJECT_DIR/backend"
source venv/bin/activate
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2 > "$PROJECT_DIR/logs/backend.log" 2>&1 &
echo $! > "$PROJECT_DIR/logs/backend.pid"
echo "  Backend PID: $(cat $PROJECT_DIR/logs/backend.pid)"

# 启动前端
echo "[2/2] 启动前端服务 (Next.js)..."
cd "$PROJECT_DIR/frontend"
nohup npm start > "$PROJECT_DIR/logs/frontend.log" 2>&1 &
echo $! > "$PROJECT_DIR/logs/frontend.pid"
echo "  Frontend PID: $(cat $PROJECT_DIR/logs/frontend.pid)"

echo ""
echo "✅ 所有服务已启动"
echo "  后端: http://localhost:8000"
echo "  前端: http://localhost:3000"
echo "  网站: http://localhost (Nginx)"
echo ""
echo "查看日志:"
echo "  tail -f $PROJECT_DIR/logs/backend.log"
echo "  tail -f $PROJECT_DIR/logs/frontend.log"
