#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
本地GEO诊断工具 - 检查本地HTML文件（无需联网）
用法: python geo_diagnostics_local.py [目录路径]
"""

import json
import re
from pathlib import Path
from datetime import datetime

class LocalGEODiagnostics:
    def __init__(self, base_dir):
        self.base_dir = Path(base_dir)
        self.results = []
        self.score = 0
        self.max_score = 100
        
    def check_file(self, filepath):
        """检查单个文件"""
        print(f"\n{'='*60}")
        print(f"GEO诊断: {filepath.name}")
        print('='*60)
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            soup = self._parse_html(html_content)
            
            result = {
                'file': filepath.name,
                'path': str(filepath.relative_to(self.base_dir)),
                'checks': {}
            }
            
            # 1. 检查标题层级结构
            result['checks']['heading_structure'] = self.check_heading_structure(soup)
            
            # 2. 检查FAQ/QA结构化数据
            result['checks']['faq_structured_data'] = self.check_faq_structured_data(soup)
            
            # 3. 检查E-E-A-T信号
            result['checks']['eeat_signals'] = self.check_eeat_signals(soup, html_content)
            
            # 4. 检查内容可读性
            result['checks']['ai_readability'] = self.check_ai_readability(soup)
            
            # 5. 检查Schema Markup
            result['checks']['schema_markup'] = self.check_schema_markup(soup)
            
            # 6. 检查内部链接结构
            result['checks']['internal_linking'] = self.check_internal_linking(soup)
            
            # 7. 检查图片alt属性
            result['checks']['image_alt'] = self.check_image_alt(soup)
            
            # 8. 检查可访问性
            result['checks']['crawlability'] = {'score': 10, 'note': '本地文件，无法检查响应时间'}
            
            self.results.append(result)
            return result
            
        except Exception as e:
            print(f"❌ 错误: {e}")
            return None
    
    def _parse_html(self, html_content):
        """简单的HTML解析（不依赖外部库）"""
        # 创建一个简单的对象来模拟BeautifulSoup的部分功能
        class SimpleSoup:
            def __init__(self, html):
                self.html = html
            
            def find_all(self, tag, **kwargs):
                # 简单实现
                results = []
                pattern = f'<{tag}[^>]*>(.*?)</{tag}>'
                matches = re.finditer(pattern, self.html, re.DOTALL | re.IGNORECASE)
                for m in matches:
                    results.append(SimpleTag(m.group(0)))
                return results
            
            def find(self, tag, **kwargs):
                results = self.find_all(tag, **kwargs)
                return results[0] if results else None
            
            def get_text(self):
                return re.sub(r'<[^>]+>', '', self.html)
        
        class SimpleTag:
            def __init__(self, html):
                self.html = html
            
            def get(self, attr, default=None):
                match = re.search(rf'{attr}=["\']([^"\']*)["\']', self.html)
                return match.group(1) if match else default
            
            def get_text(self):
                return re.sub(r'<[^>]+>', '', self.html).strip()
        
        return SimpleSoup(html_content)
    
    def check_heading_structure(self, soup):
        """检查标题层级结构"""
        print("\n📋 检查1: 标题层级结构（H1-H6）")
        
        headings = []
        for i in range(1, 7):
            pattern = f'<h{i}[^>]*>(.*?)</h{i}>'
            matches = re.finditer(pattern, soup.html, re.DOTALL | re.IGNORECASE)
            for m in matches:
                headings.append((i, m.group(1).strip()))
        
        if not headings:
            print("  ❌ 未找到任何标题标签")
            return {'score': 0, 'issues': ['缺少标题标签']}
        
        h1_count = len([h for h in headings if h[0] == 1])
        if h1_count == 0:
            print("  ⚠️  缺少H1标签")
            score = 5
        elif h1_count > 1:
            print(f"  ⚠️  找到{h1_count}个H1标签（建议只保留1个）")
            score = 8
        else:
            print("  ✅ H1标签正确（1个）")
            score = 10
        
        print(f"  找到: {', '.join([f'H{h[0]}' for h in headings[:5]])}")
        return {'score': score, 'count': len(headings), 'h1_count': h1_count}
    
    def check_faq_structured_data(self, soup):
        """检查FAQ/QA结构化数据"""
        print("\n📋 检查2: FAQ/QA结构化数据")
        
        # 检查JSON-LD中的FAQPage
        faq_schemas = []
        pattern = r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>'
        for m in re.finditer(pattern, soup.html, re.DOTALL | re.IGNORECASE):
            try:
                data = json.loads(m.group(1))
                if isinstance(data, list):
                    for item in data:
                        if item.get('@type') == 'FAQPage':
                            faq_schemas.append(item)
                elif data.get('@type') == 'FAQPage':
                    faq_schemas.append(data)
            except:
                pass
        
        if faq_schemas:
            print(f"  ✅ 找到{len(faq_schemas)}个FAQPage结构化数据")
            for faq in faq_schemas:
                questions = faq.get('mainEntity', [])
                print(f"     - 包含{len(questions)}个问答对")
            return {'score': 15, 'count': len(faq_schemas), 'questions': sum(len(f.get('mainEntity', [])) for f in faq_schemas)}
        else:
            print("  ❌ 未找到FAQPage结构化数据")
            return {'score': 0, 'needs_schema': True}
    
    def check_eeat_signals(self, soup, html_content):
        """检查E-E-A-T信号"""
        print("\n📋 检查3: E-E-A-T信号（专业性、权威性、可信度）")
        
        score = 0
        signals = []
        
        # 检查是否有作者信息（多种方式）
        if re.search(r'name=["\']author["\']', html_content, re.IGNORECASE):
            print("  ✅ 找到作者信息（meta）")
            score += 5
            signals.append('author_meta')
        
        if re.search(r'class=["\'][^"\']*author[^"\']*["\']', html_content, re.IGNORECASE):
            print("  ✅ 找到作者信息（HTML）")
            score += 5
            signals.append('author_html')
        
        # 检查是否有发布日期
        if re.search(r'name=["\']date["\']', html_content, re.IGNORECASE):
            print("  ✅ 找到发布日期（meta）")
            score += 5
            signals.append('date_meta')
        
        if re.search(r'<time[ >]', html_content, re.IGNORECASE):
            print("  ✅ 找到发布日期（time标签）")
            score += 5
            signals.append('date_time')
        
        # 检查是否有关于我们/联系方式
        if 'about.html' in html_content or '关于' in html_content:
            print("  ✅ 找到关于页面链接")
            score += 3
            signals.append('about')
        
        if '727601845@qq.com' in html_content or 'contact' in html_content.lower():
            print("  ✅ 找到联系方式")
            score += 2
            signals.append('contact')
        
        # 检查是否有参考文献/外部链接
        external_links = re.findall(r'href=["\']https?://[^"\']*["\']', html_content)
        external_links = [l for l in external_links if 'uam.city' not in l]
        if len(external_links) > 3:
            print(f"  ✅ 找到{len(external_links)}个外部链接（参考文献）")
            score += 5
            signals.append('external_links')
        
        print(f"  E-E-A-T评分: {score}/20")
        return {'score': min(score, 20), 'max': 20, 'signals': signals}
    
    def check_ai_readability(self, soup):
        """检查AI可读性"""
        print("\n📋 检查4: AI内容可读性")
        
        content = re.sub(r'<[^>]+>', ' ', soup.html)
        content = re.sub(r'\s+', ' ', content).strip()
        
        char_count = len(content)
        word_count_approx = char_count / 1.5
        
        print(f"  字符数: {char_count}, 估算词数: {word_count_approx:.0f}")
        
        if word_count_approx < 300:
            print(f"  ⚠️  内容较少")
            score = 5
        elif word_count_approx < 1000:
            print(f"  ✅ 内容长度适中")
            score = 10
        else:
            print(f"  ✅ 内容丰富")
            score = 15
        
        # 检查结构化元素
        lists = re.findall(r'<(ul|ol|table)[ >]', soup.html, re.IGNORECASE)
        if lists:
            print(f"  ✅ 找到{len(lists)}个结构化元素")
            score += 3
        
        return {'score': min(score, 18), 'word_count': int(word_count_approx)}
    
    def check_schema_markup(self, soup):
        """检查Schema Markup"""
        print("\n📋 检查5: Schema Markup（结构化数据）")
        
        schemas = []
        pattern = r'<script[^>]*application/ld\+json[^>]*>(.*?)</script>'
        for m in re.finditer(pattern, soup.html, re.DOTALL | re.IGNORECASE):
            try:
                data = json.loads(m.group(1))
                if isinstance(data, list):
                    schemas.extend(data)
                else:
                    schemas.append(data)
            except:
                pass
        
        if not schemas:
            print("  ❌ 未找到任何Schema Markup")
            return {'score': 0, 'count': 0}
        
        schema_types = [s.get('@type') for s in schemas if s.get('@type')]
        print(f"  ✅ 找到{len(schemas)}个Schema Markup")
        print(f"     类型: {', '.join(set(schema_types))}")
        
        score = 10
        if 'WebSite' in schema_types:
            score += 3
        if 'Organization' in schema_types:
            score += 3
        if 'Article' in schema_types or 'NewsArticle' in schema_types:
            score += 4
        if 'FAQPage' in schema_types:
            score += 5
        
        return {'score': min(score, 25), 'count': len(schemas), 'types': list(set(schema_types))}
    
    def check_internal_linking(self, soup):
        """检查内部链接结构"""
        print("\n📋 检查6: 内部链接结构")
        
        links = re.findall(r'<a[^>]*href=["\']([^"\']*)["\'][^>]*>', soup.html, re.IGNORECASE)
        internal_links = [l for l in links if not l.startswith('http') and not l.startswith('#')]
        
        print(f"  ✅ 找到{len(internal_links)}个内部链接")
        
        # 检查面包屑
        if 'breadcrumb' in soup.html.lower():
            print("  ✅ 找到面包屑导航")
            score = 15
        else:
            print("  ⚠️  未找到面包屑导航")
            score = 10
        
        return {'score': score, 'internal_links': len(internal_links)}
    
    def check_image_alt(self, soup):
        """检查图片alt属性"""
        print("\n📋 检查7: 图片Alt属性")
        
        images = re.findall(r'<img[^>]*>', soup.html, re.IGNORECASE)
        if not images:
            print("  ℹ️  未找到图片（无需 Alt，满分）")
            return {'score': 15, 'count': 0}
        
        with_alt = [img for img in images if 'alt=' in img]
        without_alt = [img for img in images if 'alt=' not in img]
        
        print(f"  📊 图片总数: {len(images)}")
        print(f"  ✅ 有Alt属性: {len(with_alt)}")
        print(f"  ❌ 缺少Alt属性: {len(without_alt)}")
        
        score = 10
        if len(without_alt) == 0:
            score = 15
        elif len(without_alt) > len(images) / 2:
            score = 5
        
        return {'score': score, 'total': len(images), 'with_alt': len(with_alt)}
    
    def generate_report(self):
        """生成报告"""
        print(f"\n{'='*60}")
        print("GEO诊断报告（本地文件）")
        print('='*60)
        
        total_score = 0
        max_score = 0
        
        for result in self.results:
            print(f"\n📄 {result['file']}")
            print('-'*60)
            
            page_score = 0
            for check_name, check_result in result['checks'].items():
                score = check_result.get('score', 0)
                max_score_for_check = {
                    'heading_structure': 10,
                    'faq_structured_data': 15,
                    'eeat_signals': 20,
                    'ai_readability': 18,
                    'schema_markup': 25,
                    'internal_linking': 15,
                    'image_alt': 15,
                    'crawlability': 10
                }.get(check_name, 10)
                
                page_score += score
                max_score += max_score_for_check
                
                print(f"  {check_name}: {score}/{max_score_for_check}")
            
            total_score += page_score
        
        final_score = int((total_score / max_score) * 100) if max_score > 0 else 0
        
        print(f"\n{'='*60}")
        print(f"GEO总分: {final_score}/100")
        print('='*60)
        
        if final_score >= 90:
            print("✅ GEO优化优秀！（90+分）")
        elif final_score >= 80:
            print("⚠️  GEO优化良好（80-89分）")
        elif final_score >= 60:
            print("⚠️  GEO优化一般（60-79分）")
        else:
            print("❌ GEO优化不足（<60分）")
        
        # 保存报告
        report = {
            'timestamp': datetime.now().isoformat(),
            'files': self.results,
            'total_score': final_score
        }
        
        with open('geo_diagnostics_local_report.json', 'w', encoding='utf-8') as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        
        print(f"\n📊 详细报告已保存至: geo_diagnostics_local_report.json")
        
        return final_score

def main():
    import sys
    
    base_dir = sys.argv[1] if len(sys.argv) > 1 else '.'
    
    print(f"开始本地GEO诊断: {base_dir}")
    print("=" * 60)
    
    diagnostics = LocalGEODiagnostics(base_dir)
    
    # 检查所有HTML文件
    html_files = list(Path(base_dir).glob("*.html"))
    
    if not html_files:
        print(f"❌ 未找到HTML文件: {base_dir}")
        sys.exit(1)
    
    print(f"找到 {len(html_files)} 个HTML文件\n")
    
    for filepath in sorted(html_files):
        diagnostics.check_file(filepath)
    
    score = diagnostics.generate_report()
    
    sys.exit(0 if score >= 60 else 1)

if __name__ == '__main__':
    main()
