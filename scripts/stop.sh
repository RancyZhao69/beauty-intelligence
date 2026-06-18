#!/bin/bash
# 停止所有服务
PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"

echo "停止美妆智能简报平台..."

if [ -f "$PROJECT_DIR/logs/backend.pid" ]; then
    kill $(cat "$PROJECT_DIR/logs/backend.pid") 2>/dev/null
    rm "$PROJECT_DIR/logs/backend.pid"
    echo "  ✓ 后端已停止"
fi

if [ -f "$PROJECT_DIR/logs/frontend.pid" ]; then
    kill $(cat "$PROJECT_DIR/logs/frontend.pid") 2>/dev/null
    rm "$PROJECT_DIR/logs/frontend.pid"
    echo "  ✓ 前端已停止"
fi

echo "✅ 所有服务已停止"
