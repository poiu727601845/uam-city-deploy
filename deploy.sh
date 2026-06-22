#!/bin/bash
# ============================================
# UAM.CITY — 一键部署脚本
# 自动安装 Nginx + 部署网站 + 配置域名
# ============================================

echo "=========================================="
echo "  UAM.CITY 一键部署脚本"
echo "=========================================="
echo ""

# 颜色定义
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

# 配置变量
DOMAIN="uam.city"
WEBSITE_DIR="/var/www/html/uam.city"
WEB_FILES_DIR="$(dirname "$0")"

echo -e "${YELLOW}[1/5] 检查系统依赖...${NC}"

# 安装 Nginx（如果未安装）
if ! command -v nginx &> /dev/null; then
    echo -e "${YELLOW}正在安装 Nginx...${NC}"
    apt update
    apt install -y nginx
    echo -e "${GREEN}✓ Nginx 安装完成${NC}"
else
    echo -e "${GREEN}✓ Nginx 已安装${NC}"
fi

echo ""
echo -e "${YELLOW}[2/5] 创建网站目录...${NC}"
mkdir -p "$WEBSITE_DIR"
echo -e "${GREEN}✓ 目录创建完成: $WEBSITE_DIR${NC}"

echo ""
echo -e "${YELLOW}[3/5] 部署网站文件...${NC}"
# 复制所有 HTML 文件
cp "$WEB_FILES_DIR"/*.html "$WEBSITE_DIR"/ 2>/dev/null
cp "$WEB_FILES_DIR"/robots.txt "$WEBSITE_DIR"/ 2>/dev/null
cp "$WEB_FILES_DIR"/sitemap.xml "$WEBSITE_DIR"/ 2>/dev/null
cp "$WEB_FILES_DIR"/favicon.svg "$WEBSITE_DIR"/ 2>/dev/null
# 复制 qa 目录
cp -r "$WEB_FILES_DIR"/qa "$WEBSITE_DIR"/ 2>/dev/null
echo -e "${GREEN}✓ 网站文件部署完成${NC}"

echo ""
echo -e "${YELLOW}[4/5] 配置 Nginx...${NC}"

# 创建 Nginx 配置文件
cat > /etc/nginx/sites-available/uam.city <<'NGINX_EOF'
server {
    listen 80;
    listen [::]:80;
    server_name uam.city www.uam.city;
    
    root /var/www/html/uam.city;
    index index.html;
    
    # 安全头
    add_header X-Frame-Options "SAMEORIGIN" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    
    # Gzip 压缩
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    gzip_min_length 1000;
    
    location / {
        try_files $uri $uri/ =404;
    }
    
    # 缓存静态文件
    location ~* \.(jpg|jpeg|png|gif|ico|css|js|svg|woff|woff2)$ {
        expires 30d;
        add_header Cache-Control "public, immutable";
    }
}
NGINX_EOF

# 启用站点
ln -sf /etc/nginx/sites-available/uam.city /etc/nginx/sites-enabled/

# 删除默认站点
rm -f /etc/nginx/sites-enabled/default

echo -e "${GREEN}✓ Nginx 配置完成${NC}"

echo ""
echo -e "${YELLOW}[5/5] 重启 Nginx...${NC}"
nginx -t && systemctl restart nginx
echo -e "${GREEN}✓ Nginx 重启完成${NC}"

echo ""
echo "=========================================="
echo "  ✅ 部署完成！"
echo "=========================================="
echo ""
echo "  🌐 网站地址: http://$(curl -s ifconfig.me)"
echo "  📁 网站目录: $WEBSITE_DIR"
echo "  🔧 Nginx 配置: /etc/nginx/sites-available/uam.city"
echo ""
echo "  ⚠️  提示："
echo "  1. 如需绑定域名 $DOMAIN，请在域名解析中将 A 记录指向服务器 IP"
echo "  2. 如需 HTTPS，请联系客服获取 SSL 证书"
echo "  3. 配置文件: nginx -t 测试配置，systemctl restart nginx 重启"
echo ""
echo -e "${GREEN}恭喜！你的网站已经上线！${NC}"
echo ""
