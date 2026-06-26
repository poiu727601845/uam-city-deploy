#!/usr/bin/env python3
import pathlib

qa_file = pathlib.Path(r'/c/Users/Administrator/WorkBuddy/2026-06-01-13-55-35/uam-city/qa/index.html')
print(f"文件路径: {qa_file}")
print(f"文件存在: {qa_file.exists()}")

with open(str(qa_file), 'r', encoding='utf-8') as f:
    content = f.read()

if 'class="publish-date"' in content:
    print("  ✅ 有 class='publish-date'")
else:
    print("  ❌ 缺少 class='publish-date'")

if '<time' in content:
    print("  ✅ 有 <time> 标签")
else:
    print("  ❌ 缺少 <time> 标签")

if 'class="author-info"' in content:
    print("  ✅ 有 class='author-info'")
else:
    print("  ❌ 缺少 class='author-info'")

# 查找所有 author/date 相关行
for i, line in enumerate(content.split('\n')):
    if 'author' in line.lower() or 'publish' in line.lower() or 'date' in line.lower():
        print(f"  L{i+1}: {line.strip()[:100]}")
