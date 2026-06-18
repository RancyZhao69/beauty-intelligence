#!/bin/bash
# =============================================================
# 美妆行业智能简报平台 — 裸机部署安装脚本
# 适用于: CentOS 7/8, Ubuntu 20.04/22.04, Debian 11+
# =============================================================

set -e

echo "========================================="
echo "  美妆智能简报平台 - 环境安装脚本"
echo "========================================="

# 检测系统
if [ -f /etc/redhat-release ]; then
    OS="centos"
    PKG_MGR="yum"
elif [ -f /etc/debian_version ]; then
    OS="debian"
    PKG_MGR="apt-get"
else
    echo "不支持的操作系统，请使用 CentOS 或 Ubuntu/Debian"
    exit 1
fi

echo "[1/7] 安装系统依赖..."
if [ "$OS" = "centos" ]; then
    sudo yum update -y
    sudo yum install -y git curl wget gcc make openssl-devel bzip2-devel libffi-devel zlib-devel readline-devel sqlite-devel
    sudo yum install -y epel-release
else
    sudo apt-get update
    sudo apt-get install -y git curl wget build-essential libssl-dev libbz2-dev libffi-dev zlib1g-dev libreadline-dev libsqlite3-dev
fi

echo "[2/7] 安装 Python 3.11 (pyenv)..."
if [ ! -d "$HOME/.pyenv" ]; then
    curl https://pyenv.run | bash
    echo 'export PYENV_ROOT="$HOME/.pyenv"' >> ~/.bashrc
    echo 'command -v pyenv >/dev/null || export PATH="$PYENV_ROOT/bin:$PATH"' >> ~/.bashrc
    echo 'eval "$(pyenv init -)"' >> ~/.bashrc
    export PYENV_ROOT="$HOME/.pyenv"
    export PATH="$PYENV_ROOT/bin:$PATH"
    eval "$(pyenv init -)"
fi
pyenv install -s 3.11.9
pyenv global 3.11.9

echo "[3/7] 安装 Node.js 20 (nvm)..."
if [ ! -d "$HOME/.nvm" ]; then
    curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.7/install.sh | bash
    export NVM_DIR="$HOME/.nvm"
    [ -s "$NVM_DIR/nvm.sh" ] && \. "$NVM_DIR/nvm.sh"
fi
nvm install 20
nvm use 20
nvm alias default 20

echo "[4/7] 安装 PostgreSQL 16..."
if [ "$OS" = "centos" ]; then
    sudo yum install -y https://download.postgresql.org/pub/repos/yum/reporpms/EL-$(rpm -E %{rhel})-x86_64/pgdg-redhat-repo-latest.noarch.rpm
    sudo yum install -y postgresql16-server postgresql16
    sudo /usr/pgsql-16/bin/postgresql-16-setup initdb
    sudo systemctl enable postgresql-16
    sudo systemctl start postgresql-16
else
    sudo sh -c 'echo "deb http://apt.postgresql.org/pub/repos/apt $(lsb_release -cs)-pgdg main" > /etc/apt/sources.list.d/pgdg.list'
    wget --quiet -O - https://www.postgresql.org/media/keys/ACCC4CF8.asc | sudo apt-key add -
    sudo apt-get update
    sudo apt-get install -y postgresql-16
    sudo systemctl enable postgresql
    sudo systemctl start postgresql
fi

# 创建数据库和用户
sudo -u postgres psql -c "CREATE USER beauty_admin WITH PASSWORD 'beauty_2024_secure';" 2>/dev/null || true
sudo -u postgres psql -c "CREATE DATABASE beauty_intelligence OWNER beauty_admin;" 2>/dev/null || true
sudo -u postgres psql -c "GRANT ALL PRIVILEGES ON DATABASE beauty_intelligence TO beauty_admin;" 2>/dev/null || true

echo "[5/7] 安装 Redis 7..."
if [ "$OS" = "centos" ]; then
    sudo yum install -y redis
else
    sudo apt-get install -y redis-server
fi
sudo systemctl enable redis
sudo systemctl start redis

echo "[6/7] 安装 Nginx..."
if [ "$OS" = "centos" ]; then
    sudo yum install -y nginx
else
    sudo apt-get install -y nginx
fi
sudo systemctl enable nginx

echo "[7/7] 配置项目..."
PROJECT_DIR="$HOME/beauty-intelligence"

# 后端
cd "$PROJECT_DIR/backend"
python -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# 前端
cd "$PROJECT_DIR/frontend"
npm install
npm run build

# 复制 Nginx 配置
sudo cp "$PROJECT_DIR/nginx.conf" /etc/nginx/conf.d/beauty-intelligence.conf
sudo nginx -t && sudo systemctl reload nginx

echo ""
echo "========================================="
echo "  ✅ 安装完成！"
echo "========================================="
echo ""
echo "接下来："
echo "  1. 编辑 $PROJECT_DIR/backend/.env 填入SMTP密码等配置"
echo "  2. 运行: cd $PROJECT_DIR && bash scripts/start.sh"
echo "  3. 访问: http://$(hostname -I | awk '{print $1}')"
echo ""
