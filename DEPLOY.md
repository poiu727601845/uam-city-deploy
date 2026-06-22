# UAM.CITY 云服务器部署指南

> **更新日期：** 2026-06-22  
> **服务器地址：** `140.143.210.199`  
> **SSH 用户：** `poiu727601845`  
> **SSH 密码：** `123654poiuMNBV`  
> **域名：** `uam.city`  
> **线上预览：** https://7ff908bb95854555a7092422aa602767.app.codebuddy.work

## 一键部署方案

以下方案将 UAM.CITY 网站完整部署到你的阿里云/腾讯云轻量云服务器上，包括 Nginx 安装、HTTPS 加密、自动续期，**真正的一劳永逸**。

---

## 🚀 快速部署（推荐）

### 第 1 步：连接服务器

在 **Windows 电脑** 上打开 PowerShell，执行：

```powershell
# 方法一：SCP 上传文件（推荐）
# 将整个网站目录上传到服务器
Copy-Item -Path "C:\Users\Administrator\WorkBuddy\2026-06-01-13-55-35\uam-city\*" -Destination "C:\Users\Administrator\AppData\Local\Temp\uam-city-upload\" -Recurse

# 然后在 SSH 会话中执行下面的部署命令
ssh poiu727601845@140.143.210.199
```

### 第 2 步：在服务器上执行部署（复制粘贴以下全部内容）

连接服务器后，**复制粘贴并执行**：

```bash
# 安装所有需要的软件
sudo apt update
sudo apt install -y nginx curl unzip certbot python3-certbot-nginx cron

# 清理旧配置
sudo rm -f /etc/nginx/sites-enabled/default

# 创建网站目录
sudo mkdir -p /var/www/html/uam.city

# 创建 Nginx 配置文件
sudo tee /etc/nginx/sites-available/uam.city > /dev/null << 'NGINXEOF'
server {
    listen 80;
    server_name uam.city www.uam.city;
    
    root /var/www/html/uam.city;
    index index.html;
    
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml image/svg+xml;
    gzip_min_length 1000;
    gzip_vary on;
    
    location / {
        try_files $uri $uri/ =404;
    }
    
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg|woff|woff2|ttf|eot)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
NGINXEOF

# 启用站点
sudo ln -sf /etc/nginx/sites-available/uam.city /etc/nginx/sites-enabled/

# 测试并启动 Nginx
sudo nginx -t && sudo systemctl restart nginx

# 设置目录权限
sudo chown -R www-data:www-data /var/www/html/uam.city
sudo chmod -R 755 /var/www/html/uam.city

echo "✅ Nginx 安装完成！访问 http://$(curl -s ifconfig.me) 查看"
```

---

### 第 3 步：上传网站文件

有两种方法选择其一：

#### 方法 A：WinSCP 上传（最简单）

1. 下载 [WinSCP](https://winscp.net/) 并安装
2. 新建连接，填写：
   - 主机名：`140.143.210.199`
   - 用户名：`poiu727601845`
   - 密码：`123654poiuMNBV`
   - 端口：`22`
3. 点击登录，左边找到网站文件，右边进入 `/var/www/html/uam.city/`
4. 拖拽上传所有文件

#### 方法 B：SCP 命令行上传

在 Windows PowerShell 中执行：

```powershell
# 上传整个网站目录
scp -r "C:\Users\Administrator\WorkBuddy\2026-06-01-13-55-35\uam-city\*" poiu727601845@140.143.210.199:/tmp/uam-city-files/

# 然后在 SSH 中执行移动命令：
sudo cp -r /tmp/uam-city-files/* /var/www/html/uam.city/
```

---

### 第 4 步：配置 HTTPS（免费 SSL 证书）

上传完文件后，SSH 中执行：

```bash
# 设置 HTTPS
sudo certbot --nginx -d uam.city -d www.uam.city --non-interactive --agree-tos -m 727601845@qq.com

# 设置自动续期
echo "0 3 1 * * certbot renew --quiet --renew-hook \"systemctl reload nginx\"" | sudo crontab -

echo ""
echo "🎉🎉🎉 网站部署完全成功！"
echo "   http://uam.city"
echo "   https://uam.city"
echo ""
```

---

### 第 5 步：配置域名 DNS 解析

1. 登录域名注册商控制台（阿里云/腾讯云）
2. 进入 `uam.city` 域名的 DNS 解析设置
3. 添加两条 **A 记录**：
   | 记录类型 | 主机记录 | 记录值 | TTL |
   |---------|---------|--------|-----|
   | A | `@` | `140.143.210.199` | 10分钟 |
   | A | `www` | `140.143.210.199` | 10分钟 |
4. 等待 DNS 生效（通常 5-30 分钟）

---

## ✅ 验证部署

1. 浏览器访问 `http://140.143.210.199` — 应看到网站首页
2. 浏览器访问 `https://140.143.210.199` — 应看到带锁标志的安全页面
3. 配置好域名后访问 `https://uam.city` — 一切正常！

---

## 🔧 日常维护

```bash
# 更新网站文件后，SSH 中执行
sudo systemctl restart nginx

# 查看网站日志
sudo tail -f /var/log/nginx/access.log
sudo tail -f /var/log/nginx/error.log

# 查看证书状态
sudo certbot certificates
```

## ❓ 故障排查

| 问题 | 解决方法 |
|------|----------|
| 访问显示 403 Forbidden | `sudo chown -R www-data:www-data /var/www/html/uam.city` |
| 访问显示 502 Bad Gateway | `sudo systemctl restart nginx` |
| 域名无法访问 | 检查 DNS 解析：`nslookup uam.city` |
| HTTPS 证书过期 | `sudo certbot renew --force-renew` |
| Nginx 配置错误 | `sudo nginx -t` 测试配置 |

---

## 📋 完整文件清单

部署成功后，服务器上应有以下文件：

```
/var/www/html/uam.city/
├── index.html          ← 首页
├── policy.html         ← 政策法规
├── technology.html     ← 技术进展
├── enterprise.html     ← 企业动态
├── investment.html     ← 投资趋势
├── report.html         ← 行业报告
├── tools.html          ← 工具导航
├── search.html         ← 搜索
├── seo-dashboard.html  ← SEO 数据看板
├── robots.txt          ← SEO  Robots 文件
├── sitemap.xml         ← SEO 站点地图
├── favicon.svg         ← 网站图标
├── DEPLOY.md           ← 部署文档
└── qa/
    └── index.html      ← 常见问题问答
```
