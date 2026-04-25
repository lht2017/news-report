# 财经快讯 - 多端适配优化与App打包指南

## 一、项目概述

本项目已完成多端适配优化，支持PC端、平板端、移动端全平台，响应式布局，并基于Capacitor 6.x支持打包成iOS/Android原生App。

## 二、多端适配优化

### 2.1 PC端优化
- 大屏适配：内容区最大宽度限制在1920px，避免内容拉伸过宽
- Hover交互：卡片hover时有轻微的阴影和缩放效果
- 侧边栏折叠：折叠后保留图标导航，- 路由预加载：导航项hover时预加载对应路由资源

- 图片优化：使用Next.js Image组件，自动压缩、懒加载

### 2.2 移动端优化
- 安全区域适配：顶部避开刘海屏，底部避开手势条
- 触摸优化：最小点击区域44px*44px
- 禁止缩放：禁用双击放大，优化滚动体验
- 输入框优化：字体大小16px，避免键盘遮挡

- 骨架屏：使用skeleton-shimmer动画，避免布局偏移

### 2.3 全局优化
- 错误边界：页面加载失败时显示错误提示和重试按钮
- 无障碍适配：支持键盘导航、屏幕阅读器
- 主题适配：支持深色/浅色主题切换

## 三、Capacitor App打包

### 3.1 环境准备

```bash
# 1. 安装Capacitor CLI
npm install @capacitor/core @capacitor/cli @capacitor/android @capacitor/ios

npm install @capacitor/status-bar @capacitor/keyboard @capacitor/splash-screen @capacitor/share

# 2. 初始化Capacitor
npx cap init

# 3. 添加平台
npx cap add android
npx cap add ios
```

### 3.2 配置说明

项目根目录已创建 `capacitor.config.ts` 文件，包含以下配置：

- **appId**: `com.newsreport.app`
- **appName**: 财经快讯
- **webDir**: `out` (Next.js静态导出目录)
- **plugins**: 
  - StatusBar: 状态栏样式配置
  - Keyboard: 键盘配置
  - SplashScreen: 启动页配置
  - Share: 原生分享功能

### 3.3 打包步骤

#### Web端构建
```bash
# 1. 构建Next.js项目
npm run build

# 2. 导出静态文件
npx cap copy
```

#### iOS打包
```bash
# 1. 打开iOS项目
npx cap open ios

# 2. 在Xcode中:
#    - 选择目标设备或模拟器
#    - 点击运行按钮
#    - Product > Archive 打包IPA

```

#### Android打包
```bash
# 1. 打开Android项目
npx cap open android

# 2. 在Android Studio中:
#    - 选择模拟器或连接真机
#    - Build > Build Bundle(s) 打包APK
```

### 3.4 原生功能适配

#### 状态栏适配
- iOS: 自动适配安全区域
- Android: 沉浸式状态栏

#### 返回键处理
- Android返回键: 返回上一页而非退出App

#### 原生分享
- 调用系统分享弹窗分享内容

### 3.5 图标配置

在 `public/icons/` 目录放置以下尺寸的图标：

- `icon-72x72.png`
- `icon-96x96.png`
- `icon-128x128.png`
- `icon-144x144.png`
- `icon-152x152.png`
- `icon-192x192.png`
- `icon-384x384.png`
- `icon-512x512.png`
- `apple-touch-icon.png` (180x180)
- `favicon-16x16.png`
- `favicon-32x32.png`

## 四、Web端部署

### 4.1 Vercel部署

```bash
# 1. 安装Vercel CLI
npm i -g vercel

# 2. 部署
vercel

# 3. 生产环境部署
vercel --prod
```

### 4.2 Nginx部署

```bash
# 1. 构建项目
npm run build

# 2. 复制.next目录到服务器
scp -r .next root@server:/var/www/news-report

# 3. Nginx配置
server {
    listen 80;
    server_name news-report.com;
    
    location / {
        root /var/www/news-report;
        try_files $uri = /$uri;
    }
    
    location ~* {
        proxy_pass http://127.0.0.1:3000;
        proxy_http_version 1.1;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

## 五、性能优化建议

- 首屏加载时间目标: ≤2s
- Lighthouse性能评分目标: ≥90分
- 图片使用WebP格式
- 开启Gzip压缩
- 使用CDN加速静态资源

