# 后端部署文档

## 1. 服务器准备

### 1.1 服务器要求
- 配置: 4核8G以上，带宽5M以上
- 系统: Ubuntu 22.04 LTS
- 存储: 50GB以上SSD

### 1.2 安装Docker

```bash
# 更新系统
sudo apt update && sudo apt upgrade -y

# 安装Docker
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

# 安装Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.23.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### 1.3 配置防火墙

```bash
sudo ufw allow 22
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

## 2. 部署配置

### 2.1 克隆代码

```bash
mkdir -p /opt/news-report
cd /opt/news-report
git clone https://github.com/your-repo/news-report.git .
```

### 2.2 配置环境变量

```bash
cd backend
cp .env.prod.example .env.prod
nano .env.prod
```

必须修改的配置项:
- POSTGRES_PASSWORD
- MONGO_PASSWORD
- REDIS_PASSWORD
- JWT_SECRET_KEY
- WECHAT_WEBHOOK_URL
- DOMAINFRONTEND
- DOMAINBACKEND

### 2.3 配置SSL证书

```bash
# Let's Encrypt
sudo apt install certbot
sudo certbot certonly --standalone -d your-backend-domain.com

mkdir -p ssl
sudo cp /etc/letsencrypt/live/your-backend-domain.com/fullchain.pem ssl/cert.pem
sudo cp /etc/letsencrypt/live/your-backend-domain.com/privkey.pem ssl/key.pem
```

## 3. 启动服务

```bash
cd /opt/news-report/backend
mkdir -p logs data

# 启动服务
docker-compose -f docker-compose.prod.yml up -d --build

# 查看状态
docker-compose -f docker-compose.prod.yml ps

# 创建索引
docker-compose -f docker-compose.prod.yml exec api python scripts/create_indexes.py
```

## 4. 验证服务

```bash
curl http://localhost:8000/health
curl http://localhost:8000/docs
```

## 5. 监控日志

```bash
# 查看日志
docker-compose -f docker-compose.prod.yml logs -f api

# Prometheus: http://your-server-ip:9090
# Grafana: http://your-server-ip:3000
```

## 6. 备份

```bash
# PostgreSQL备份
docker-compose -f docker-compose.prod.yml exec -T postgres pg_dump -U news_report_user news_report > backup.sql

# MongoDB备份
docker-compose -f docker-compose.prod.yml exec -T mongodb mongodump --archive > backup.archive
```
