.PHONY: help start stop restart logs status clean shell build dev

# ============================================================
# Makefile - 常用命令快捷方式
# ============================================================

# 默认目标
help:
	@echo "需求分析课程作业提交及在线评改系统 - Docker 部署"
	@echo ""
	@echo "常用命令:"
	@echo "  make start     构建并启动所有服务"
	@echo "  make stop      停止所有服务"
	@echo "  make restart   重启所有服务"
	@echo "  make logs      查看所有服务日志"
	@echo "  make status    查看服务状态"
	@echo "  make clean     清理容器和数据卷"
	@echo "  make build     仅构建镜像"
	@echo "  make shell-b   进入后端容器"
	@echo "  make shell-f   进入前端容器"
	@echo "  make shell-m   进入MySQL"

start:
	bash deploy.sh start

stop:
	bash deploy.sh stop

restart:
	bash deploy.sh restart

logs:
	docker compose logs -f --tail=100

status:
	docker compose ps

clean:
	bash deploy.sh clean

build:
	docker compose build

shell-b:
	docker compose exec backend /bin/bash

shell-f:
	docker compose exec frontend /bin/sh

shell-m:
	docker compose exec mysql mysql -u root -p

# 本地开发（不使用Docker）
dev-backend:
	cd backend && python app.py

dev-frontend:
	cd frontend && pnpm dev
