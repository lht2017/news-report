# 前端部署文档

## 1. 环境准备

```bash
# 安装Node.js
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.39.0/install.sh | bash
source ~/.bashrc
nvm install 18
nvm use 18
```

## 2. 配置环境变量

创建 `.env.production`:

```bash
NEXT_PUBLIC_API_BASE_URL=https://your-backend-domain.com/api/v1
NEXT_PUBLIC_APP_NAME=财经资讯聚合平台
```

## 3. Vercel部署（推荐）

```bash
# 安装CLI
npm install -g vercel

# 登录
vercel login

# 部署
cd frontend
vercel --prod
```

配置域名:
1. Vercel Dashboard -> Settings -> Domains
2. 添加自定义域名
3. 配置DNS解析

## 4. App打包

### iOS

```bash
npx cap add ios
npx cap sync ios
npx cap open ios
# Xcode中Archive -> Distribute App
```

### Android

```bash
npx cap add android
npx cap sync android
npx cap open android
# Android Studio中Build -> Generate Signed Bundle/APK
```

## 5. 性能优化

- 使用Next.js Image组件优化图片
- 使用dynamic import代码分割
- 配置缓存策略
