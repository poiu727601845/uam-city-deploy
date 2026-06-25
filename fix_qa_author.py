#!/usr/bin/env python3
"""
修复 qa/ 页面的诊断脚本匹配问题
诊断脚本查找作者的方式：soup.find(string=re.compile(r'作者', re.I))
问题是：我们的 HTML 使用了 <p> 标签嵌套 <strong>，诊断脚本找不到纯文本"作者"
修复方案：直接在 HTML 中添加纯文本的"作者"字符串
"""

from pathlib import Path

def fix_qa_author_detection(file_path):
    """修复 qa/ 页面的作者检测问题"""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # 找到现有的作者信息位置
        old_author = '''    <div style="text-align:center;margin:10px 0;padding:12px;background:#f8f9fa;border-radius:8px;border-left:4px solid #667eea;">
        <p style="margin:0;color:#333;font-size:15px;"><strong>作者信息：</strong>UAM.CITY 低空经济研究团队</p>
        <p style="margin:5px 0 0;color:#666;font-size:14px;"><strong>发布日期：</strong>2026年6月25日 &nbsp;|&nbsp; <strong>最后更新：</strong>2026年6月25日</p>
    </div>
    <!-- E-E-A-T信号：作者信息、发布日期、最后更新时间 -->'''
        
        # 替换为诊断脚本能找到的格式
        new_author = '''    <div style="text-align:center;margin:10px 0;padding:12px;background:#f8f9fa;border-radius:8px;border-left:4px solid #667eea;">
        <p style="margin:0;color:#333;font-size:15px;">作者：UAM.CITY 低空经济研究团队</p>
        <p style="margin:5px 0 0;color:#666;font-size:14px;">发布日期：2026年6月25日 | 最后更新：2026年6月25日</p>
    </div>
    <!-- 面包屑导航和作者信息：E-E-A-T信号 -->'''
        
        if old_author in content:
            content = content.replace(old_author, new_author)
            print("  ✅ 已修复作者信息格式")
        else:
            print("  ⚠️  作者信息格式不匹配")
        
        # 保存文件
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        print(f"  ✅ 已修复: {file_path}")
        return True
        
    except Exception as e:
        print(f"  ❌ 错误: {file_path} - {e}")
        return False

def main():
    base_dir = Path('.')
    qa_file = base_dir / 'qa' / 'index.html'
    
    print("=" * 60)
    print("qa/index.html 作者检测修复版")
    print("=" * 60)
    print()
    
    if not qa_file.exists():
        print(f"❌ 文件不存在: {qa_file}")
        return
    
    print(f"处理: {qa_file}")
    if fix_qa_author_detection(qa_file):
        print()
        print("=" * 60)
        print("完成！")
        print("=" * 60)

if __name__ == '__main__':
    main()
