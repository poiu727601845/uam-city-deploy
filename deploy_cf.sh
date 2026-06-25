#!/bin/bash
# ============================================
# UAM.CITY — Cloudflare Pages API 一键部署
# 用法: bash deploy_cf.sh <project-name> <api-token>
# ============================================

PROJECT_NAME="uam-city"
API_TOKEN="$1"
DEPLOY_DIR="$(dirname "$0")"

if [ -z "$API_TOKEN" ]; then
    echo "❌ 请提供 Cloudflare API Token"
    echo "用法: bash deploy_cf.sh <api-token>"
    exit 1
fi

echo "=========================================="
echo "  UAM.CITY → Cloudflare Pages 部署"
echo "=========================================="
echo ""

# 1. 打包网站文件为 zip
echo "[1/3] 打包网站文件..."
TEMP_ZIP="deploy-build.zip"
rm -f "$TEMP_ZIP"

cd "$DEPLOY_DIR"

# 排除不需要的文件
ZIP_CONTENT=""
for f in *.html *.txt *.xml *.json *.svg; do
    [ -f "$f" ] && ZIP_CONTENT="$ZIP_CONTENT $f"
done
ZIP_CONTENT="$ZIP_CONTENT robots.txt sitemap.xml"

# 创建子目录
mkdir -p _build
cp $ZIP_CONTENT _build/ 2>/dev/null
if [ -d "articles" ]; then cp -r articles _build/; fi
if [ -d "qa" ]; then cp -r qa _build/; fi

# 打包
cd _build && zip -r "../$TEMP_ZIP" . 2>/dev/null
cd "$DEPLOY_DIR"
rm -rf _build

echo "   打包完成: $(du -h "$TEMP_ZIP" | cut -f1)"
echo ""

# 2. 上传到 Cloudflare Pages
echo "[2/3] 上传到 Cloudflare Pages..."
RESPONSE=$(curl -s -X POST "https://api.cloudflare.com/client/v4/accounts/6dd11d51b12444e9516ce199e1a46444/workers/pages/deployments/upload_zip" \
    -H "Authorization: Bearer $API_TOKEN" \
    -H "X-CF-PAGE-PROJECT: $PROJECT_NAME" \
    -F "zip_file=@$TEMP_ZIP;type=application/zip")

echo "   响应: $RESPONSE"
echo ""

# 3. 清理临时文件
rm -f "$TEMP_ZIP"
echo "[3/3] 清理完成"
echo ""
echo "=========================================="
echo "  ✅ 部署完成！"
echo "=========================================="
echo ""
echo "  🌐 预览: https://${PROJECT_NAME}.pages.dev"
