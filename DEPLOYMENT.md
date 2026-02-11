# 部署指南

## 本地开发环境

### 1. 数据库初始化

```bash
# 启动 MySQL
mysql -u root -p

# 执行初始化脚本
mysql -u root -p < database/init.sql
```

### 2. 后端启动

```bash
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 复制环境配置
cp .env.example .env
# 编辑 .env 文件，填入长桥 API 密钥等配置

# 启动服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问: http://localhost:8000/docs 查看 API 文档

### 3. 前端启动

```bash
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

访问: http://localhost:3000

## Docker 部署

### 使用 Docker Compose 一键启动

```bash
# 启动所有服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

服务地址:
- 前端: http://localhost:3000
- 后端: http://localhost:8000
- MySQL: localhost:3306
- Redis: localhost:6379

## 生产环境部署

### 1. 环境准备

- Python 3.11+
- Node.js 18+
- MySQL 8.0+
- Redis 7+
- Nginx (可选)

### 2. 后端部署

```bash
cd backend

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
export DATABASE_URL="mysql+pymysql://user:pass@host:3306/option_scanner"
export LONGBRIDGE_APP_KEY="your_key"
export LONGBRIDGE_APP_SECRET="your_secret"
export LONGBRIDGE_ACCESS_TOKEN="your_token"

# 使用 gunicorn 启动
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
```

### 3. 前端部署

```bash
cd frontend

# 构建生产版本
npm run build

# 使用 Nginx 托管 dist 目录
# 配置 Nginx 反向代理到后端 API
```

### 4. Nginx 配置示例

```nginx
server {
    listen 80;
    server_name your-domain.com;

    # 前端
    location / {
        root /path/to/frontend/dist;
        try_files $uri $uri/ /index.html;
    }

    # 后端 API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### 5. 使用 Supervisor 管理进程

```ini
[program:option_scanner_backend]
command=/path/to/venv/bin/gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
directory=/path/to/backend
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/option_scanner/backend.log
```

## 配置说明

### 长桥 API 配置

1. 登录长桥开放平台: https://open.longbridgeapp.com
2. 创建应用获取 API 密钥
3. 在 `.env` 文件中配置:
   - LONGBRIDGE_APP_KEY
   - LONGBRIDGE_APP_SECRET
   - LONGBRIDGE_ACCESS_TOKEN

### 邮件通知配置

在 `.env` 文件中配置 SMTP:
```
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### Webhook 配置

支持企业微信、飞书等 Webhook:
```
WEBHOOK_ENABLED=True
WEBHOOK_URL=https://your-webhook-url
```

## 监控和维护

### 日志查看

```bash
# 后端日志
tail -f backend/logs/app.log

# Docker 日志
docker-compose logs -f backend
```

### 数据库备份

```bash
mysqldump -u root -p option_scanner > backup_$(date +%Y%m%d).sql
```

### 定时任务

系统内置定时扫描任务，默认每 15 分钟执行一次。
可在系统配置页面或 `.env` 文件中修改:
```
SCAN_INTERVAL_MINUTES=15
```

## 故障排查

### 后端无法启动

1. 检查数据库连接
2. 检查 Python 依赖是否完整安装
3. 查看日志文件

### 前端无法访问后端

1. 检查 CORS 配置
2. 检查代理配置 (vite.config.js)
3. 确认后端服务正常运行

### 长桥 API 调用失败

1. 检查 API 密钥配置
2. 检查网络连接
3. 查看 API 调用限制

## 性能优化

1. 使用 Redis 缓存期权数据
2. 配置数据库连接池
3. 启用 Nginx gzip 压缩
4. 使用 CDN 加速静态资源
