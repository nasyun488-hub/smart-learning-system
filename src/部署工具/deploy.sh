#!/bin/bash
# 智能伴学系统一键部署脚本
# 版本: 1.0.0
# 支持系统: Ubuntu 22.04 LTS / CentOS 7+
# 功能: 自动化部署智能伴学系统生产环境

set -e  # 遇到错误立即退出
set -o pipefail  # 管道命令失败也退出

# 颜色输出定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# 日志文件
LOG_FILE="/var/log/smartlearning_deploy.log"
TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

# 函数：输出带颜色的日志
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
    echo "[INFO] $TIMESTAMP - $1" >> "$LOG_FILE"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
    echo "[SUCCESS] $TIMESTAMP - $1" >> "$LOG_FILE"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
    echo "[WARNING] $TIMESTAMP - $1" >> "$LOG_FILE"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
    echo "[ERROR] $TIMESTAMP - $1" >> "$LOG_FILE"
    exit 1
}

# 函数：检查命令是否存在
check_command() {
    if ! command -v "$1" &> /dev/null; then
        log_error "必需的命令 '$1' 未安装，请检查系统环境"
    fi
}

# 函数：检查操作系统
check_os() {
    log_info "检查操作系统..."
    if [ -f /etc/os-release ]; then
        . /etc/os-release
        OS=$ID
        VERSION=$VERSION_ID
        log_info "检测到操作系统: $OS $VERSION"
    else
        log_error "无法检测操作系统"
    fi
    
    case $OS in
        ubuntu)
            if [[ "$VERSION" != "22.04" && "$VERSION" != "20.04" ]]; then
                log_warning "当前版本 $VERSION 未充分测试，建议使用 Ubuntu 22.04 LTS"
            fi
            ;;
        centos|rhel)
            if [[ "$VERSION" < "7" ]]; then
                log_error "CentOS/RHEL 版本需 >= 7"
            fi
            ;;
        *)
            log_warning "非官方支持的操作系统 $OS，继续执行但可能遇到兼容性问题"
            ;;
    esac
}

# 函数：安装系统依赖
install_dependencies() {
    log_info "安装系统依赖包..."
    
    if [ "$OS" == "ubuntu" ]; then
        apt-get update -y || log_error "apt更新失败"
        apt-get install -y \
            python3.10 \
            python3.10-venv \
            python3-pip \
            mysql-server \
            redis-server \
            nginx \
            supervisor \
            git \
            curl \
            wget \
            build-essential \
            libssl-dev \
            libffi-dev \
            python3-dev \
            pkg-config \
            || log_error "Ubuntu依赖安装失败"
            
    elif [ "$OS" == "centos" ] || [ "$OS" == "rhel" ]; then
        yum update -y || log_error "yum更新失败"
        yum install -y \
            python3.10 \
            python3.10-pip \
            mysql-server \
            redis \
            nginx \
            supervisor \
            git \
            curl \
            wget \
            gcc \
            gcc-c++ \
            make \
            openssl-devel \
            libffi-devel \
            python3-devel \
            || log_error "CentOS依赖安装失败"
            
        # 启动MySQL和Redis
        systemctl start mysqld
        systemctl enable mysqld
        systemctl start redis
        systemctl enable redis
    else
        log_error "不支持的操作系统: $OS"
    fi
    
    log_success "系统依赖安装完成"
}

# 函数：配置MySQL数据库
setup_mysql() {
    log_info "配置MySQL数据库..."
    
    # 检查MySQL是否运行
    if ! systemctl is-active --quiet mysql || ! systemctl is-active --quiet mysqld; then
        log_warning "MySQL服务未运行，尝试启动..."
        if [ "$OS" == "ubuntu" ]; then
            systemctl start mysql || log_error "启动MySQL失败"
        else
            systemctl start mysqld || log_error "启动MySQL失败"
        fi
    fi
    
    # 生成随机密码
    MYSQL_ROOT_PASS=$(openssl rand -base64 16)
    SMARTLEARNING_DB_PASS=$(openssl rand -base64 16)
    
    # 安全初始化MySQL（Ubuntu 22.04 MySQL 8.0+）
    if [ "$OS" == "ubuntu" ]; then
        mysql -u root -e "
ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY '$MYSQL_ROOT_PASS';
FLUSH PRIVILEGES;
" || log_warning "MySQL root密码设置可能已存在，继续执行"
    fi
    
    # 创建应用数据库和用户
    mysql -u root -p"$MYSQL_ROOT_PASS" -e "
CREATE DATABASE IF NOT EXISTS smartlearning CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER IF NOT EXISTS 'smartlearning_user'@'localhost' IDENTIFIED BY '$SMARTLEARNING_DB_PASS';
GRANT ALL PRIVILEGES ON smartlearning.* TO 'smartlearning_user'@'localhost';
FLUSH PRIVILEGES;
" || log_error "创建数据库和用户失败"
    
    # 保存数据库凭据到配置文件
    cat > /etc/smartlearning_db.conf << EOF
# 智能伴学系统数据库配置
# 自动生成于: $TIMESTAMP
[smartlearning]
host = localhost
database = smartlearning
user = smartlearning_user
password = $SMARTLEARNING_DB_PASS
charset = utf8mb4
EOF
    
    chmod 600 /etc/smartlearning_db.conf
    log_success "MySQL数据库配置完成"
    
    # 显示凭据信息（仅首次部署时显示）
    log_info "MySQL root密码: $MYSQL_ROOT_PASS"
    log_info "应用数据库密码已保存至 /etc/smartlearning_db.conf"
}

# 函数：配置Redis缓存
setup_redis() {
    log_info "配置Redis缓存..."
    
    # 创建专用配置文件
    cat > /etc/redis/smartlearning_redis.conf << EOF
# 智能伴学系统Redis配置
bind 127.0.0.1
port 6379
timeout 0
tcp-keepalive 300
daemonize yes
supervised systemd
pidfile /var/run/redis/redis-server.pid
loglevel notice
logfile /var/log/redis/redis-server.log
databases 16
save 900 1
save 300 10
save 60 10000
stop-writes-on-bgsave-error yes
rdbcompression yes
rdbchecksum yes
dbfilename dump.rdb
dir /var/lib/redis
requirepass $(openssl rand -base64 16)
maxmemory 256mb
maxmemory-policy allkeys-lru
appendonly yes
appendfilename "appendonly.aof"
appendfsync everysec
no-appendfsync-on-rewrite no
auto-aof-rewrite-percentage 100
auto-aof-rewrite-min-size 64mb
EOF
    
    # 重启Redis使配置生效
    systemctl restart redis || log_error "重启Redis失败"
    log_success "Redis缓存配置完成"
}

# 函数：部署应用代码
deploy_application() {
    log_info "部署智能伴学系统应用代码..."
    
    # 创建应用目录
    APP_DIR="/opt/smart-learning"
    mkdir -p "$APP_DIR"
    
    # 复制当前目录代码到应用目录
    if [ -d "./src" ]; then
        cp -r ./* "$APP_DIR/" || log_error "复制应用代码失败"
    else
        log_warning "未在当前位置找到src目录，尝试从git克隆..."
        cd "$APP_DIR"
        git clone https://github.com/smartlearning-edu/smart-learning-system.git . || log_error "Git克隆失败"
    fi
    
    # 创建虚拟环境
    cd "$APP_DIR"
    python3.10 -m venv venv || log_error "创建Python虚拟环境失败"
    
    # 安装Python依赖
    source venv/bin/activate
    pip install --upgrade pip || log_error "升级pip失败"
    
    if [ -f "requirements.txt" ]; then
        pip install -r requirements.txt || log_error "安装Python依赖失败"
    else
        log_warning "未找到requirements.txt，安装核心依赖"
        pip install numpy pandas scikit-learn matplotlib flask sqlalchemy redis || log_error "安装核心依赖失败"
    fi
    
    # 创建必要的目录
    mkdir -p logs data/backups data/uploads outputs/monitor outputs/evaluation
    
    # 设置目录权限
    chown -R www-data:www-data "$APP_DIR" || log_warning "更改目录所有者失败，继续执行"
    chmod -R 755 "$APP_DIR"
    
    log_success "应用代码部署完成"
}

# 函数：配置Supervisor进程管理
setup_supervisor() {
    log_info "配置Supervisor进程管理..."
    
    # 创建应用Supervisor配置
    cat > /etc/supervisor/conf.d/smartlearning.conf << EOF
[program:smartlearning_api]
command=/opt/smart-learning/venv/bin/python src/main.py --start
directory=/opt/smart-learning
autostart=true
autorestart=true
startretries=3
startsecs=10
stopwaitsecs=60
user=www-data
stdout_logfile=/opt/smart-learning/logs/api_stdout.log
stderr_logfile=/opt/smart-learning/logs/api_stderr.log
environment=PYTHONPATH="/opt/smart-learning",SMARTLEARNING_ENV="production"

[program:smartlearning_worker]
command=/opt/smart-learning/venv/bin/python src/worker.py
directory=/opt/smart-learning
autostart=true
autorestart=true
startretries=3
startsecs=10
stopwaitsecs=60
user=www-data
stdout_logfile=/opt/smart-learning/logs/worker_stdout.log
stderr_logfile=/opt/smart-learning/logs/worker_stderr.log
environment=PYTHONPATH="/opt/smart-learning",SMARTLEARNING_ENV="production"
EOF
    
    # 重新加载Supervisor配置
    supervisorctl reread || log_error "Supervisor配置读取失败"
    supervisorctl update || log_error "Supervisor配置更新失败"
    
    log_success "Supervisor配置完成"
}

# 函数：配置Nginx反向代理
setup_nginx() {
    log_info "配置Nginx反向代理..."
    
    # 创建Nginx站点配置
    cat > /etc/nginx/sites-available/smartlearning << EOF
# 智能伴学系统Nginx配置
server {
    listen 80;
    server_name smartlearning.local;
    root /opt/smart-learning;
    
    # 访问日志
    access_log /opt/smart-learning/logs/nginx_access.log;
    error_log /opt/smart-learning/logs/nginx_error.log;
    
    # 静态文件服务
    location /static/ {
        alias /opt/smart-learning/static/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
    
    # 媒体文件服务
    location /media/ {
        alias /opt/smart-learning/data/uploads/;
        expires 30d;
        add_header Cache-Control "public";
    }
    
    # API反向代理
    location /api/ {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # 超时设置
        proxy_connect_timeout 300s;
        proxy_send_timeout 300s;
        proxy_read_timeout 300s;
    }
    
    # WebSocket支持
    location /ws/ {
        proxy_pass http://127.0.0.1:8080;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
    }
    
    # 根目录重定向到前端
    location / {
        try_files \$uri @frontend;
    }
    
    location @frontend {
        proxy_pass http://127.0.0.1:8080;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
    }
}
EOF
    
    # 启用站点
    ln -sf /etc/nginx/sites-available/smartlearning /etc/nginx/sites-enabled/ || log_error "创建Nginx站点链接失败"
    
    # 测试Nginx配置
    nginx -t || log_error "Nginx配置测试失败"
    
    # 重启Nginx
    systemctl restart nginx || log_error "重启Nginx失败"
    
    log_success "Nginx配置完成"
}

# 函数：初始化系统数据
initialize_system() {
    log_info "初始化系统数据..."
    
    cd /opt/smart-learning
    source venv/bin/activate
    
    # 运行数据库初始化脚本
    if [ -f "src/database/init_db.py" ]; then
        python src/database/init_db.py --create-tables --seed-data || log_error "数据库初始化失败"
    else
        log_warning "未找到数据库初始化脚本，跳过数据初始化"
    fi
    
    # 运行插件注册
    if [ -f "src/plugin_framework/plugin_registry.py" ]; then
        python -c "
from src.plugin_framework.plugin_registry import PluginRegistry
registry = PluginRegistry()
registered = registry.scan_plugins()
print(f'已注册插件: {registered}')
" || log_warning "插件注册过程可能有警告"
    fi
    
    log_success "系统数据初始化完成"
}

# 函数：健康检查
health_check() {
    log_info "执行部署后健康检查..."
    
    # 检查服务状态
    services=("nginx" "supervisor" "redis")
    if [ "$OS" == "ubuntu" ]; then
        services+=("mysql")
    else
        services+=("mysqld")
    fi
    
    for service in "${services[@]}"; do
        if systemctl is-active --quiet "$service"; then
            log_success "服务 $service 运行正常"
        else
            log_error "服务 $service 未运行"
        fi
    done
    
    # 检查API接口
    if curl -f http://localhost:80/api/v1/health > /dev/null 2>&1; then
        log_success "API接口健康检查通过"
    else
        log_warning "API接口暂不可用（可能仍在启动中）"
    fi
    
    log_success "健康检查完成，系统部署成功！"
}

# 主部署流程
main() {
    log_info "开始智能伴学系统部署流程..."
    log_info "详细日志记录到: $LOG_FILE"
    
    # 检查执行权限
    if [[ $EUID -ne 0 ]]; then
        log_error "请使用root权限执行此脚本: sudo $0"
    fi
    
    # 执行部署步骤
    check_os
    install_dependencies
    setup_mysql
    setup_redis
    deploy_application
    setup_supervisor
    setup_nginx
    initialize_system
    health_check
    
    # 部署完成信息
    log_success "========================================"
    log_success "智能伴学系统部署完成！"
    log_success "部署时间: $TIMESTAMP"
    log_success "应用目录: /opt/smart-learning"
    log_success "访问地址: http://服务器IP"
    log_success "API健康检查: http://服务器IP/api/v1/health"
    log_success "Supervisor管理: supervisorctl status"
    log_success "日志目录: /opt/smart-learning/logs/"
    log_success "========================================"
    
    # 重要安全提示
    log_warning "重要安全提示："
    log_warning "1. 请立即修改MySQL root密码"
    log_warning "2. 检查/etc/smartlearning_db.conf文件权限"
    log_warning "3. 配置防火墙允许80端口访问"
    log_warning "4. 建议配置HTTPS证书"
}

# 执行主函数
main "$@"