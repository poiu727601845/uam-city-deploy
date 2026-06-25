#!/usr/bin/env python3
"""
UAM.CITY 全站链接健康检查工具
检查所有内部链接的相对路径是否正确、锚点是否存活
用法: python check_internal_links.py [站点根目录]
"""
import os, re, sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")

def find_html(root):
    return sorted(root.rglob("*.html"))

def read(path):
    try: return path.read_text(encoding="utf-8")
    except: return None

def parse_hrefs(html):
    return re.findall(r'<a\s[^>]*?href=["\']([^"\']+)["\']', html, re.I)

def parse_ids(html):
    return set(re.findall(r'\bid=["\']([^"\']+)["\']', html))

def parse_rel_hrefs(html):
    """提取 src 属性中的引用"""
    return re.findall(r'<link\s[^>]*?href=["\']([^"\']+)["\']', html, re.I)

def parse_script_vars(html):
    """提取 JS 中硬编码的 href 值"""
    hrefs = re.findall(r'(?:href|location\.href|assign|navigate)\s*[:=]\s*["\']([^"\']+)["\']', html, re.I)
    return hrefs

def parse_dynamic_links(js_code):
    """提取 JS 字符串模板中的相对路径"""
    return re.findall(r'(?:href|url)\s*[:=]\s*["\']([^"\']*\$\{[^}]+\}[^"\']*)["\']', js_code)

def resolve(base_file, href):
    if href.startswith("http://") or href.startswith("https://"):
        return None  # 外部链接
    if href.startswith("mailto:") or href.startswith("javascript:"):
        return None
    if href.startswith("#"):
        return ("anchor", href[1:])  # 锚点链接

    if href.startswith("/"):
        return (None, ROOT / href.lstrip("/"))  # 绝对路径

    base_dir = base_file.parent
    return ("file", base_dir / os.path.normpath(href))

# ---------- 扫描 ----------
files = find_html(ROOT)
print(f"🔍 扫描 {len(files)} 个 HTML 文件...\n")

issues = []  # (file, line_no, href, issue_desc, severity)
ok = []

for fp in files:
    rel = fp.relative_to(ROOT)
    content = read(fp)
    if content is None:
        issues.append((rel, "?", "N/A", "无法读取文件", "ERROR"))
        continue

    lines = content.splitlines()

    # 1) 检查 <a href="...">
    for i, line in enumerate(lines, 1):
        for href in re.finditer(r'<a\s[^>]*?href=["\']([^"\']+)["\']', line):
            href_val = href.group(1)
            target = resolve(fp, href_val)
            if target is None:
                continue
            kind, val = target
            if kind == "anchor":
                ids = parse_ids(content)
                if val not in ids:
                    issues.append((rel, i, f"#{val}", f'锚点 "#{val}" 在 {rel} 中不存在', "warn"))
            else:
                if val is not None and not val.exists():
                    issues.append((rel, i, href_val, f'目标文件不存在: {val.relative_to(ROOT)}', "error"))
                else:
                    ok.append((rel, i, href_val))

    # 2) 检查 <link href="..."> 引用不存在的资源
    for i, line in enumerate(lines, 1):
        for href in re.finditer(r'<link\s[^>]*?href=["\']([^"\']+)["\']', line):
            href_val = href.group(1)
            target = resolve(fp, href_val)
            if target is None: continue
            kind, val = target
            if kind == "file" and val is not None and not val.exists():
                issues.append((rel, i, href_val, f'引用资源不存在: {val.relative_to(ROOT)}', "error"))

    # 3) 检查 JS 中的硬编码链接
    for i, line in enumerate(lines, 1):
        if 'href="' in line or 'href=\'' in line or 'window.location' in line or '.assign(' in line:
            for href in re.finditer(r'(?:href\s*[:=]\s*["\']|location\s*[:=]\s*)["\']([^"\']+)["\']', line):
                href_val = href.group(1)
                target = resolve(fp, href_val)
                if target is None: continue
                kind, val = target
                if kind == "file" and val is not None and not val.exists():
                    issues.append((rel, i, href_val, f'JS 中引用文件不存在: {val.relative_to(ROOT)}', "error"))
                elif kind == "anchor":
                    ids = parse_ids(content)
                    if val not in ids:
                        issues.append((rel, i, f"#{val}", f'JS 中锚点 "#{val}" 不存在', "warn"))

# ---------- 输出 ----------
print("=" * 72)
print(f"{'✅ 正常链接':<72s}")
print("=" * 72)
for r, ln, h in ok:
    print(f"  {r}:{ln:4d}  {h}")
print(f"\n  共 {len(ok)} 个正常链接\n")

print("=" * 72)
print(f"{'⚠️  发现问题':<72s}")
print("=" * 72)
if not issues:
    print("  ✅ 未发现任何问题！")
else:
    err_count = sum(1 for _,_,_,_,s in issues if s == "error")
    warn_count = sum(1 for _,_,_,_,s in issues if s == "warn")
    print(f"  总计 {len(issues)} 个问题 ({err_count} 个错误, {warn_count} 个警告)\n")
    for rel, ln, href, desc, sev in issues:
        icon = "🔴" if sev == "error" else "🟡"
        print(f"  {icon} {rel}:{ln:<4d}  {href:<30s} → {desc}")

print("\n" + "=" * 72)
print(f"{'✅ 巡检完成':<72s}")
print("=" * 72)
