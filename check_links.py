#!/usr/bin/env python3
"""
UAM.CITY 网站链接巡检工具
检查所有内部链接的有效性
用法: python check_links.py
"""

import os
import re
from pathlib import Path

ROOT_DIR = Path(__file__).parent

def find_html_files(directory):
    """递归查找所有 HTML 文件"""
    html_files = []
    for ext in ('*.html', '*.htm'):
        html_files.extend(directory.rglob(ext))
    return sorted(html_files)

def parse_links(html_content, base_dir):
    """从 HTML 中提取所有内部链接"""
    links = []
    # 匹配 href="xxx"
    pattern = r'<a\s+[^>]*?href=["\']([^"\']+)["\'][^>]*>'
    
    for match in re.finditer(pattern, html_content, re.IGNORECASE):
        href = match.group(1)
        
        # 跳过外部链接
        if href.startswith('http://') or href.startswith('https://'):
            continue
        
        # 跳过 mailto:
        if href.startswith('mailto:'):
            continue
        
        # 跳过 JavaScript
        if href.startswith('javascript:'):
            continue
        
        # 跳过锚点链接 (#xxx)
        if href.startswith('#'):
            links.append({
                'type': 'anchor',
                'target': href[1:],  # 去掉 #
                'raw': href
            })
            continue
        
        links.append({
            'type': 'file',
            'target': href,
            'raw': href
        })
    
    return links

def resolve_path(base_file, href):
    """解析相对路径为绝对路径"""
    base_dir = base_file.parent
    
    # 处理 ../
    if href.startswith('../'):
        href = os.path.relpath(href, str(base_dir))
        return ROOT_DIR / href
    elif href.startswith('./'):
        href = href[2:]
        return base_dir / href
    else:
        return base_dir / href

def check_anchors(html_content):
    """检查页面中所有的 id 属性"""
    ids = set()
    # 匹配 id="xxx"
    pattern = r'id=["\']([^"\']+)["\']'
    for match in re.finditer(pattern, html_content, re.IGNORECASE):
        ids.add(match.group(1))
    return ids

def main():
    print("=" * 70)
    print("🔍 UAM.CITY 网站链接巡检")
    print("=" * 70)
    
    html_files = find_html_files(ROOT_DIR)
    
    if not html_files:
        print("❌ 未找到任何 HTML 文件")
        return
    
    print(f"\n📂 找到 {len(html_files)} 个 HTML 文件\n")
    
    issues = []
    
    for html_file in html_files:
        rel_path = html_file.relative_to(ROOT_DIR)
        
        try:
            content = html_file.read_text(encoding='utf-8')
        except Exception as e:
            issues.append({
                'file': str(rel_path),
                'line': '?',
                'issue': f'读取文件失败: {e}',
                'severity': '严重'
            })
            continue
        
        # 提取所有链接
        links = parse_links(content, ROOT_DIR)
        
        # 检查文件链接
        for link in links:
            if link['type'] == 'file':
                resolved = resolve_path(html_file, link['raw'])
                resolved_str = str(resolved)
                
                if not resolved.exists():
                    issues.append({
                        'file': str(rel_path),
                        'line': '?',
                        'link': link['raw'],
                        'target': resolved_str,
                        'issue': f'目标文件不存在: {resolved}',
                        'severity': '严重'
                    })
        
        # 检查锚点链接
        anchors_on_page = check_anchors(content)
        
        for link in links:
            if link['type'] == 'anchor':
                if link['target'] not in anchors_on_page:
                    issues.append({
                        'file': str(rel_path),
                        'line': '?',
                        'link': '#' + link['target'],
                        'issue': f'锚点 #{link["target"]} 在页面中不存在',
                        'severity': '轻微'
                    })
    
    # 输出结果
    print("-" * 70)
    if issues:
        print(f"⚠️  发现 {len(issues)} 个问题：\n")
        for i, issue in enumerate(issues, 1):
            severity_icon = '🔴' if issue['severity'] == '严重' else '🟡'
            print(f"{i}. {severity_icon} [{issue['severity']}] {issue['file']}")
            if 'link' in issue:
                print(f"   链接: {issue['link']}")
            if 'target' in issue:
                print(f"   目标: {issue['target']}")
            print(f"   问题: {issue['issue']}")
            print()
    else:
        print("✅ 未发现任何问题！所有链接都有效。")
    
    print("=" * 70)
    print(f"📊 巡检完成")
    if issues:
        severe = sum(1 for i in issues if i['severity'] == '严重')
        minor = sum(1 for i in issues if i['severity'] != '严重')
        print(f"   严重问题: {severe}")
        print(f"   轻微问题: {minor}")
    else:
        print("   全部链接正常 ✓")
    print("=" * 70)

if __name__ == '__main__':
    main()
