# ============================================================
# 前端 Dockerfile - 多阶段构建
# Stage 1: Node.js 构建 Vue 应用
# Stage 2: Nginx 托管静态文件 + API 反向代理
# 构建上下文: 项目根目录
# ============================================================

# ---- 构建阶段 ----
FROM node:22-alpine AS builder

WORKDIR /app

# 利用 Docker 缓存层：先复制依赖文件
COPY frontend/package.json ./

# 使用 pnpm 安装依赖（比 npm 更快更省空间）
RUN corepack enable && corepack prepare pnpm@latest --activate \
    && pnpm install --frozen-lockfile

# 复制源码并构建
COPY frontend/ .
RUN pnpm build

# ---- 运行阶段 ----
FROM nginx:alpine

# 安装 curl 用于健康检查
RUN apk add --no-cache curl

# 删除默认 Nginx 配置
RUN rm -f /etc/nginx/conf.d/default.conf

# 复制自定义 Nginx 配置
COPY nginx.conf /etc/nginx/conf.d/default.conf

# 从构建阶段复制打包好的静态文件
COPY --from=builder /app/dist /usr/share/nginx/html

# 健康检查
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost/ || exit 1

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
