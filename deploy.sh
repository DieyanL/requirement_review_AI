#!/bin/bash
# ============================================================
# Docker 一键部署脚本
# 用法: bash deploy.sh [start|stop|restart|logs|status|clean]
# ============================================================

set -e

PROJECT_NAME="bishe-system"

# 颜色
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info()  { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn()  { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# 检查依赖
check_deps() {
    if ! command -v docker &> /dev/null; then
        log_error "Docker 未安装，请先安装 Docker: https://docs.docker.com/get-docker/"
        exit 1
    fi
    if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
        log_error "Docker Compose 未安装，请先安装 Docker Compose"
        exit 1
    fi
}

# 检查 .env 文件
check_env() {
    if [ ! -f ".env" ]; then
        log_warn ".env 文件不存在，从 .env.example 创建..."
        cp .env.example .env
        log_warn "请编辑 .env 文件修改默认密码等配置！"
    fi
}

# 启动服务
start() {
    check_deps
    check_env
    log_info "正在构建并启动所有服务..."
    docker compose up -d --build
    log_info "服务启动完成！"
    echo ""
    echo "┌─────────────────────────────────────────────┐"
    echo "│  需求分析课程作业提交及在线评改系统           │"
    echo "├─────────────────────────────────────────────┤"
    echo "│  前端页面:  http://localhost                 │"
    echo "│  后端API:   http://localhost:8080/api/health  │"
    echo "│  数据库:    localhost:3307                   │"
    echo "│                                              │"
    echo "│  默认管理员: admin / admin123456              │"
    echo "└─────────────────────────────────────────────┘"
    echo ""
    log_warn "首次启动可能需要1-2分钟初始化数据库，请耐心等待..."
}

# 停止服务
stop() {
    log_info "正在停止所有服务..."
    docker compose down
    log_info "服务已停止"
}

# 重启服务
restart() {
    log_info "正在重启所有服务..."
    docker compose restart
    log_info "服务已重启"
}

# 查看日志
logs() {
    docker compose logs -f --tail=100 ${1:-}
}

# 查看状态
status() {
    docker compose ps
}

# 清理（删除容器+数据卷）
clean() {
    log_warn "此操作将删除所有容器和数据卷（数据库数据将丢失）！"
    read -p "确认删除？[y/N] " confirm
    if [[ "$confirm" == "y" || "$confirm" == "Y" ]]; then
        docker compose down -v
        rm -rf uploads/
        log_info "清理完成"
    else
        log_info "已取消"
    fi
}

# 进入容器
shell() {
    case ${1:-backend} in
        backend) docker compose exec backend /bin/bash ;;
        mysql)   docker compose exec mysql mysql -u root -p ;;
        frontend) docker compose exec frontend /bin/sh ;;
        *) log_error "未知服务: $1 (可用: backend, mysql, frontend)" ;;
    esac
}

# 主入口
case ${1:-start} in
    start)   start ;;
    stop)    stop ;;
    restart) restart ;;
    logs)    logs $2 ;;
    status)  status ;;
    clean)   clean ;;
    shell)   shell $2 ;;
    *)
        echo "用法: bash deploy.sh [命令]"
        echo ""
        echo "命令:"
        echo "  start      构建并启动所有服务（默认）"
        echo "  stop       停止所有服务"
        echo "  restart    重启所有服务"
        echo "  logs [服务] 查看日志 (可选: backend/frontend/mysql)"
        echo "  status     查看服务运行状态"
        echo "  clean      删除容器和数据卷（危险操作）"
        echo "  shell [服务] 进入容器终端"
        ;;
esac
