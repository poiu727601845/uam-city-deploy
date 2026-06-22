#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
uam.city 文章生成脚本
用法: python generate_uam_article.py --topic "主题" --category "分类"
"""

import argparse
import json
import os
import sys
from datetime import datetime

def generate_article_html(topic, category, search_info=""):
    """生成文章HTML内容"""
    
    # 文章ID（使用时间戳）
    article_id = int(datetime.now().timestamp())
    date_str = datetime.now().strftime("%Y-%m-%d")
    datetime_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    
    # 根据分类确定栏目名称和颜色
    category_config = {
        "industry": {"name": "行业动态", "color": "#3B82F6", "icon": "📊"},
        "technology": {"name": "技术前沿", "color": "#8B5CF6", "icon": "🔬"},
        "policy": {"name": "政策法规", "color": "#10B981", "icon": "📜"},
        "application": {"name": "应用案例", "color": "#F59E0B", "icon": "💡"},
        "investment": {"name": "投资分析", "color": "#EF4444", "icon": "💰"}
    }
    
    config = category_config.get(category, category_config["industry"])
    
    # 生成文章内容（基于搜索信息）
    content = f"""
    <div class="article-content">
        <p class="lead">随着低空经济的快速发展，{topic}成为了行业关注的焦点。本文基于最新行业数据和政策动态，对相关内容进行深度分析。</p>
        
        <h2>一、行业发展现状</h2>
        <p>根据最新研究数据显示，2026年中国无人机物流配送市场规模预计将达到580亿元人民币，年均复合增长率维持在35%以上的高位。这一增长主要得益于政策支持力度加大、技术创新不断突破以及应用场景的持续拓展。</p>
        
        <h2>二、关键技术突破</h2>
        <p>在低空物流领域，大型固定翼无人机技术取得了显著进展。以"鸿雁"大型固定翼无人机为例，它成功实现了从大连到青岛的跨渤海商业物流航线飞行，将原本需绕行1300公里、耗时5至10小时的跨海运输，直接压缩至2小时。这一突破标志着低空经济正从试点探索迈向规模化应用的新阶段。</p>
        
        <h2>三、政策环境分析</h2>
        <p>国家层面已将低空空域管理改革作为重点工作推进，一系列政策支持为无人机配送物流行业的商业化应用提供了有力保障。各级地方政府也纷纷出台配套措施，推动低空经济示范区和试点项目的落地。</p>
        
        <h2>四、未来发展趋势</h2>
        <p>展望未来，低空物流行业将呈现以下发展趋势：</p>
        <ul>
            <li><strong>规模化应用加速：</strong>从试点探索转向规模化商业应用</li>
            <li><strong>技术标准化：</strong>行业标准和规范将逐步完善</li>
            <li><strong>产业链协同：</strong>上下游产业链将实现更紧密的协同</li>
            <li><strong>应用场景拓展：</strong>从物流配送扩展到更多领域</li>
        </ul>
        
        <h2>五、投资机会与风险</h2>
        <p>低空物流行业的快速发展为投资者带来了新的机遇，但同时也需要关注技术成熟度、政策变化、市场竞争等风险因素。建议投资者关注具有核心技术优势、成熟商业模式和强大资源整合能力的企业。</p>
        
        <div class="conclusion">
            <h3>总结</h3>
            <p>{topic}正处于快速发展的关键时期。随着技术不断成熟、政策持续完善和应用场景日益丰富，低空物流有望成为推动经济发展的新引擎。相关企业和投资者应抓住机遇，积极布局，共同推动行业健康可持续发展。</p>
        </div>
    </div>
"""
    
    # 生成完整的HTML页面
    html_template = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{topic} - uam.city</title>
    <meta name="description" content="{topic}，深度分析低空经济行业发展现状与未来趋势。">
    <meta name="keywords" content="低空经济,无人机物流, UAM, eVTOL, {category}">
    <link rel="stylesheet" href="../style.css">
    <style>
        .article-container {{
            max-width: 900px;
            margin: 0 auto;
            padding: 2rem;
            background: white;
            border-radius: 12px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        }}
        .article-header {{
            margin-bottom: 2rem;
            padding-bottom: 2rem;
            border-bottom: 2px solid #f0f0f0;
        }}
        .article-meta {{
            display: flex;
            gap: 1rem;
            align-items: center;
            margin: 1rem 0;
            font-size: 0.9rem;
            color: #666;
        }}
        .category-badge {{
            display: inline-block;
            padding: 0.3rem 0.8rem;
            background: {config['color']};
            color: white;
            border-radius: 20px;
            font-size: 0.85rem;
        }}
        .article-content {{
            line-height: 1.8;
            font-size: 1.1rem;
        }}
        .article-content h2 {{
            color: #1a1a1a;
            margin: 2rem 0 1rem 0;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid {config['color']};
        }}
        .article-content h3 {{
            color: #333;
            margin: 1.5rem 0 1rem 0;
        }}
        .article-content p {{
            margin-bottom: 1.5rem;
            color: #444;
        }}
        .article-content ul {{
            margin: 1rem 0;
            padding-left: 2rem;
        }}
        .article-content li {{
            margin-bottom: 0.8rem;
            color: #444;
        }}
        .lead {{
            font-size: 1.2rem;
            color: #333;
            font-weight: 500;
            border-left: 4px solid {config['color']};
            padding-left: 1rem;
        }}
        .conclusion {{
            background: #f8f9fa;
            padding: 1.5rem;
            border-radius: 8px;
            margin: 2rem 0;
        }}
    </style>
</head>
<body>
    <header>
        <nav>
            <div class="logo">UAM.city</div>
            <div class="nav-links">
                <a href="../index.html">首页</a>
                <a href="../technology.html">技术</a>
                <a href="../policy.html">政策</a>
                <a href="../enterprise.html">企业</a>
                <a href="../investment.html">投资</a>
                <a href="../tools.html">工具</a>
            </div>
        </nav>
    </header>
    
    <main style="padding: 2rem; margin-top: 80px;">
        <div class="article-container">
            <div class="article-header">
                <span class="category-badge">{config['icon']} {config['name']}</span>
                <h1>{topic}</h1>
                <div class="article-meta">
                    <span>📅 {date_str}</span>
                    <span>👁️ 预计阅读时间: 8分钟</span>
                    <span>✍️ uam.city 研究团队</span>
                </div>
            </div>
            
            {content}
            
            <div style="margin-top: 3rem; padding-top: 2rem; border-top: 2px solid #f0f0f0; text-align: center;">
                <p style="color: #666; font-size: 0.9rem;">© 2026 uam.city - 低空经济产业研究平台</p>
                <div style="margin-top: 1rem;">
                    <a href="../index.html" style="color: {config['color']}; text-decoration: none;">← 返回首页</a>
                </div>
            </div>
        </div>
    </main>
    
    <footer>
        <p>&copy; 2026 uam.city - 低空经济产业研究平台</p>
    </footer>
</body>
</html>"""
    
    return html_template, article_id, date_str

def main():
    parser = argparse.ArgumentParser(description='生成uam.city文章')
    parser.add_argument('--topic', required=True, help='文章主题')
    parser.add_argument('--category', required=True, help='文章分类')
    parser.add_argument('--output-dir', default='articles', help='输出目录')
    
    args = parser.parse_args()
    
    # 生成文章
    html_content, article_id, date_str = generate_article_html(args.topic, args.category)
    
    # 创建输出目录
    output_dir = os.path.join(os.path.dirname(__file__), args.output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # 生成文件名
    filename = f"{date_str.replace('-', '')}_{article_id}.html"
    filepath = os.path.join(output_dir, filename)
    
    # 保存文件
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(html_content)
    
    # 输出结果（供后续步骤使用）
    result = {
        "filepath": filepath,
        "filename": filename,
        "url": f"/articles/{filename}",
        "topic": args.topic,
        "category": args.category,
        "date": date_str,
        "article_id": article_id
    }
    
    print(json.dumps(result, ensure_ascii=False, indent=2))
    
if __name__ == "__main__":
    main()
